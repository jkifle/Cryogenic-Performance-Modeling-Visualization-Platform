import os
import sys
from PySpice.Spice.NgSpice.Shared import NgSpiceShared

# --- CONFIGURATION ---
DLL_BIN_PATH = r'C:\Spice64_dll\dll-vs'
DLL_FILE = os.path.join(DLL_BIN_PATH, 'ngspice.dll')

# Force Windows to see the DLL folder for dependencies
os.environ['PATH'] = DLL_BIN_PATH + os.pathsep + os.environ.get('PATH', '')

# Patching PySpice for Ngspice v43 compatibility
class CryoNgSpiceShared(NgSpiceShared):
    def _check_version(self):
        return True # Bypass version check

NgSpiceShared.LIBRARY_PATH = DLL_FILE
NgSpiceShared.new_instance = classmethod(lambda cls, **kwargs: CryoNgSpiceShared(**kwargs))

from PySpice.Spice.Netlist import Circuit
from PySpice.Unit import *

def run_verification():
    print(f"--- Cryo-Platform Environment Check ---")
    
    # Create a basic test circuit
    circuit = Circuit('Verification')
    circuit.V('input', 'input', circuit.gnd, 1.2@u_V)
    circuit.R(1, 'input', circuit.gnd, 1@u_kOhm)

    try:
        # Initialize the shared instance manually to send bypass commands
        simulator = circuit.simulator(temperature=25, nominal_temperature=25)
        ngspice = simulator._ngspice_shared
        
        # This tells Ngspice where to find its scripts if spinit failed
        ngspice.exec_command(f'set scripts={DLL_BIN_PATH}')
        
        analysis = simulator.operating_point()
        v_check = float(analysis.nodes['input'])
        
        print(f"✅ STATUS: SUCCESS")
        print(f"✅ VOLTAGE DETECTED: {v_check}V")
        print(f"--- Ready for Cryogenic Modeling ---")
        return True
    except Exception as e:
        print(f"❌ STATUS: FAILED")
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    run_verification()