import matplotlib.pyplot as plt
import numpy as np
from IIR_form2 import IIR_form2 as iir2
from scipy import signal

csv = np.loadtxt("raw_ppg.csv", delimiter=",")
ppg_signal = csv.copy()
num_samples = len(ppg_signal)
fs = 150

plt.figure()
plt.title("filtered ppg signal")
#plt.ylim(-0.1, 0.1)
plt.plot(ppg_signal)
plt.show()

f = np.abs(np.fft.fft(ppg_signal))

frequencyAxis = np.linspace(0, fs, num_samples)

plt.figure()
plt.title("frequency spectrum")
plt.plot(frequencyAxis, f)
plt.show()

