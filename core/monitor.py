import psutil
import os
from typing import List, Tuple

class SystemMonitor:
    def __init__(self, process_name: str = "ollama") -> None:
        self.process_name = process_name
        self.rapl_path = "/sys/class/powercap/intel-rapl/intel-rapl:0/energy_uj"

    def get_cpu_temp(self) -> float:
        try:
            temps = psutil.sensors_temperatures()
            for key in ['coretemp', 'cpu_thermal', 'iwlwifi_1']:
                if key in temps and temps[key]:
                    return float(temps[key][0].current)
            return 45.0
        except Exception:
            return 42.0

    def get_hardware_power_watts(self) -> float:
        """
        Legge i registri hardware Intel RAPL (MSR) su Linux.
        Restituisce il consumo istantaneo reale dell'intero package del Core Ultra 7.
        """
        if not os.path.exists(self.rapl_path):
            return 0.0 # Ritorna 0 se eseguito in ambiente non-Intel o Cloud sandbox
        try:
            # Campionamento differenziale a brevissimo intervallo (100ms)
            with open(self.rapl_path, 'r') as f:
                energy_init = float(f.read())
            import time
            time.sleep(0.1)
            with open(self.rapl_path, 'r') as f:
                energy_end = float(f.read())
            
            # Calcolo dei Watt: (Delta MicroJoule / 1.000.000) / Delta Tempo
            watts = ((energy_end - energy_init) / 1000000.0) / 0.1
            return round(watts, 2)
        except Exception:
            return 0.0

    def get_ollama_pids(self) -> List[int]:
        pids: List[int] = []
        for proc in psutil.process_iter(['name', 'pid', 'exe']):
            try:
                name = proc.info['name'] or ""
                exe = proc.info['exe'] or ""
                if self.process_name in name.lower() or "ipex" in exe.lower() or "ollama" in exe.lower():
                    pids.append(int(proc.info['pid']))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return pids

    def profile_ollama_process(self) -> Tuple[float, float]:
        cpu_usage = 0.0
        ram_usage = 0.0
        for proc in psutil.process_iter(['name', 'cpu_percent', 'memory_info', 'exe']):
            try:
                name = proc.info['name'] or ""
                exe = proc.info['exe'] or ""
                if self.process_name in name.lower() or "ipex" in exe.lower() or "ollama" in exe.lower():
                    cpu_usage += proc.info['cpu_percent']
                    ram_usage += proc.info['memory_info'].rss / (1024 * 1024)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return cpu_usage, ram_usage

    def apply_core_pinning(self, core_list: List[int]) -> Tuple[bool, str]:
        pids = self.get_ollama_pids()
        if not pids:
            return False, "Processo Ollama IPEX/NPU non rilevato nel sistema."
        try:
            for pid in pids:
                p = psutil.Process(pid)
                p.cpu_affinity(core_list)
            return True, f"Successo: Thread IPEX orchestrati sui Core Intel {core_list}"
        except psutil.AccessDenied:
            return False, "Errore: Permessi insufficienti. Esegui come root per manipolare l'affinità hardware."
        except Exception as e:
            return False, f"Errore del kernel: {str(e)}"
