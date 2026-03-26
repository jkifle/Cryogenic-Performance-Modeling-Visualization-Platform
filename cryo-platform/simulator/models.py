from django.db import models
from django.contrib.auth.models import User

class SimulationRun(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    circuit_type = models.CharField(max_length=50)  # e.g., 'inverter', 'multiplier'
    temperature = models.FloatField()  # Kelvin
    supply_voltage = models.FloatField()  # Volts
    technology_node = models.CharField(max_length=20)  # '180nm'
    
    # Results
    delay_ps = models.FloatField()  # picoseconds
    power_mW = models.FloatField()  # milliwatts
    energy_fJ = models.FloatField()  # femtojoules
    leakage_nA = models.FloatField()  # nanoamps
    
    notes = models.TextField(blank=True)
    # user = models.ForeignKey(User, on_delete=models.CASCADE) # Optional for now

class ComparisonStudy(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    baseline_temp = models.FloatField(default=300)
    comparison_temps = models.JSONField()  # e.g., [77, 4]
    circuit_types = models.JSONField()  # e.g., ['inverter', 'adder']
    results = models.JSONField()  # Aggregated data for charts