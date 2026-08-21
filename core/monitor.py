import psutil
from typing import List, Tuple

class SystemMonitor:
    def __init__(self, process_name: str = "ollama") -> None:
        self.process_name = process_name

    def get_cpu_temp(self) -> float:
        try:
            temps = psutil.sensors_temperatures()
            for key in ['coretemp', 'cpu_thermal', 'k10temp', 'intel_powerclamp']:
                if key in temps and temps[key]:
                    return float(temps[key].current)
            return 45.0
        except Exception:
            return 42.0

    def get_ollama_pids(self) -> List[int]:
        pids: List[int] = []
        # Cerchiamo sia "ollama" che varianti legate a ipex/intel nei processi attivi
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
            return True, f"Successo: Thread NPU/Host mappati sui Core {core_list}"
        except psutil.AccessDenied:
            return False, "Errore: Permessi insufficienti. Esegui la dashboard con più privilegi."
        except Exception as e:
            return False, f"Errore imprevisto del kernel: {str(e)}"
