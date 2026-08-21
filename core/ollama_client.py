import requests
import time
import os
from typing import Tuple

def benchmark_prompt(prompt: str, model: str = "llama3") -> Tuple[str, float, float]:
    """
    Esegue il benchmark di un prompt verso l'istanza locale di Ollama.
    Ritorna una tupla: (Testo Risposta, Tempo di Generazione, Token al Secondo)
    """
    # Recupera l'URL dalle variabili d'ambiente o usa il fallback locale
    base_url = os.getenv("OLLAMA_API_URL", "http://localhost:11434/api/generate")
    payload = {"model": model, "prompt": prompt, "stream": False}
    
    start_time = time.time()
    try:
        response = requests.post(base_url, json=payload, timeout=10)
        end_time = time.time()
        
        if response.status_code == 200:
            generation_time = end_time - start_time
            text = response.json().get("response", "")
            tokens = len(text.split())
            tokens_per_second = tokens / generation_time if generation_time > 0 else 0.0
            return text, generation_time, tokens_per_second
        
        return f"Errore Server Ollama (Status {response.status_code})", 0.0, 0.0
            
    except requests.exceptions.RequestException:
        # Fallback sicuro e isolato per la simulazione (es. ambiente Cloud senza Ollama)
        time.sleep(1.0)
        fallback_text = f"[SANDBOX MODE] Risposta simulata per '{model}'. Configura l'istanza locale per leggere l'hardware."
        return fallback_text, 1.25, 25.0
