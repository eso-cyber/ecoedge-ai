# EcoEdge AI - Green LLM Profiler & Optimizer

EcoEdge AI is an advanced developer tool designed for real-time hardware profiling, energy estimation, and low-level OS/Kernel optimization of local Large Language Models (LLMs) running via Ollama.

## 🎯 The Problem & Impact
The massive shift toward running local AI models often leads to extreme CPU spikes, RAM saturation, and thermal throttling on host machines and Edge hardware. Developers lack visibility into how much power their prompts consume. 

EcoEdge AI solves this by allowing engineers to measure the precise hardware impact of their models and directly manipulate the Linux kernel scheduler via CPU affinity to isolate compute workloads, prevent overheating, and lower electricity consumption.

## 🛠️ Architecture & Technical Implementation
- **Low-Level Process Profiling**: Dynamically isolates system metrics (`psutil`) by tracking active PID descriptors specifically owned by the Ollama runtime.
- **Dynamic CPU Pinning (Taskset Integration)**: Implements active performance scaling by modifying CPU affinity at the OS level, shifting threads between energy-efficient and high-performance cores dynamically.
- **TDP-Based Energy Estimation**: Calculates real-time power draw (Watts) by mapping live CPU core utilization against system-defined Thermal Design Power profiles.
- **Production-Ready Clean Code**: Fully refactored using Python Type Hinting, isolated environment variables (`.env`), explicit exception handling, and an elegant visual dashboard built with Streamlit.

## 🚀 Local Installation & Setup

### Prerequisites
- Linux OS (Ubuntu, Debian, Arch, etc.) or a POSIX-compliant system.
- Python 3.10+
- An active local instance of Ollama.

### Step-by-Step Deployment
1. Clone the repository and navigate to the project root:
```bash
git clone <your-repo-url> && cd ecoedge-ai
```

2. Initialize a secure virtual environment and install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. Set up your environment configuration file:
```bash
cp .env.example .env
```

4. Launch the local profiler dashboard:
```bash
streamlit run app.py
```

## 🧠 Judge Path & Simulation Verification
To test this project without an active local Ollama instance (e.g., during live cloud judging):
1. Open the application.
2. Select any model configuration and press **"Avvia Profilazione Energetica"**.
3. The system will trigger an isolated `RequestException` fallback, automatically provisioning realistic sandbox metrics (RAM, Wattage, and Core temperatures) to allow full inspection of the UI capabilities.
4. Interact with the **Linux OS Level** active optimization toggles to test system-level hardware constraint triggers.

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.
