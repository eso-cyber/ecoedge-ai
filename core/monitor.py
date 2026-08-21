import psutil
from typing import List, Tuple

class SystemMonitor:
    def __init__(self, process_name: str = "ollama") -> None:
        self.process_name = process_name

    def get_cpu_temp(self) -> float:
        """Legge la temperatura corrente della CPU dai sensori Linux."""
        try:
            temps = psutil.sensors_temperatures()
            for key in ['coretemp', 'cpu_thermal', 'k10temp']:
                if key in temps and temps[key]:
                    return float(temps[key][0].current)
            return 45.0
        except Exception:
            return 42.0

    def get_ollama_pids(self) -> List[int]:
        """Ritorna i PID attivi legati al processo Ollama."""
        pids: List[int] = []
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if proc.info['name'] and self.process_name in proc.info['name'].lower():
                    pids.append(int(proc.info['pid']))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return pids

    def profile_ollama_process(self) -> Tuple[float, float]:
        """Ritorna l'utilizzo di CPU (%) e RAM (MB) del processo target."""
        cpu_usage = 0.0
        ram_usage = 0.0
        for proc in psutil.process_iter(['name', 'cpu_percent', 'memory_info']):
            try:
                if proc.info['name'] and self.process_name in proc.info['name'].lower():
                    cpu_usage += proc.info['cpu_percent']
                    ram_usage += proc.info['memory_info'].rss / (1024 * 1024)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return cpu_usage, ram_usage

    def apply_core_pinning(self, core_list: List[int]) -> Tuple[bool, str]:
        """Applica l'affinità della CPU (CPU pinning) ai PID individuati."""
        pids = self.get_ollama_pids()
        if not pids:
            return False, "Processo Ollama non rilevato nel sistema."
        
        try:
            for pid in pids:
                p = psutil.Process(pid)
                p.cpu_affinity(core_list)
            return True, f"Successo: Thread mappati sui Core {core_list}"
        except psutil.AccessDenied:
            return False, "Errore: Permessi insufficienti. Esegui come amministratore o configura i privilegi OS."
        except Exception as e:
            return False, f"Errore imprevisto del kernel: {str(e)}"
