import numpy as np
import matplotlib.pyplot as plt

class CryogenicMOSFET:
    def __init__(self, W=1e-6, L=180e-9, process_node='180nm'):
        self.W = W
        self.L = L
        self.process = process_node
        
    def threshold_voltage(self, T):
        """VT increases as temperature decreases"""
        VT_300K = 0.4  # V at room temp
        alpha = 0.0005 # V/K (Temperature coefficient)
        return VT_300K + alpha * (300 - T) 

    def mobility(self, T):
        """Mobility increases significantly at low T due to reduced phonon scattering"""
        mu_300K = 500  # cm²/V·s
        # Using a power law: mu(T) = mu_300K * (300/T)^zeta
        zeta = 1.5 
        return mu_300K * (300 / T) ** zeta

    def leakage_current(self, T, VDD=1.2):
        """Exponential reduction at low T (Subthreshold leakage)"""
        k = 8.617e-5  # Boltzmann constant in eV/K
        Ea = 0.6      # Activation energy in eV
        I_300K = 1e-9 # 1nA at room temp
        return I_300K * np.exp((-Ea/k) * (1/T - 1/300))

    def calculate_delay(self, T, VDD=1.2, C_load=1e-15):
        """Simplified RC Delay model"""
        mu = self.mobility(T)
        VT = self.threshold_voltage(T)
        # ID_sat approximation for delay proportionality
        return C_load * VDD / (mu * (VDD - VT)**2)

# --- QUICK VALIDATION PLOT ---
if __name__ == "__main__":
    temps = [300, 250, 200, 150, 100, 77, 4]
    mos = CryogenicMOSFET()
    
    vt_values = [mos.threshold_voltage(t) for t in temps]
    mu_values = [mos.mobility(t) for t in temps]
    
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.plot(temps, vt_values, 'ro-')
    plt.title("Threshold Voltage (VT) vs Temp")
    plt.xlabel("Temp (K)"); plt.ylabel("Volts")

    plt.subplot(1, 2, 2)
    plt.plot(temps, mu_values, 'bo-')
    plt.title("Mobility (mu) vs Temp")
    plt.xlabel("Temp (K)"); plt.ylabel("cm^2/V*s")
    
    plt.tight_layout()
    plt.show()