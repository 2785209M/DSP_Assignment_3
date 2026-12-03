import numpy as np
import scipy.signal as sc
from IIR_form1 import IIR_form1
from IIR_form2 import IIR_form2
import matplotlib.pyplot as plt
from IIR_form1_fixedpoint import IIR_form1_fixedpoint as iirFixedPoint

class IIR_chain:
    def __init__(self, secondOrderFilters):
        self.SecondOrderFilters = secondOrderFilters

    def filter(self, x):
        #Pass the input through the chain of filters
        for f in self.SecondOrderFilters:
            x = f.filter(x)
        return x

    def getImpulseResponse(self, fs):
        #Clear the existing buffers
        for f in self.SecondOrderFilters:
            f.clearBuffers()

        #Ensure num_samples is long enough to get good resolution
        num_samples = fs * 5

        #Define the impulse and impulse response as int if for fixedpoint and float otherwise
        if isinstance(self.SecondOrderFilters[0], iirFixedPoint):
            impulse = np.zeros(num_samples, dtype=np.int64)
            impulse[0] = 1 << self.SecondOrderFilters[0].Q
            impulseResponse = np.zeros(num_samples, dtype=np.int64)
            out_dtype = np.int64
        else:
            impulse = np.zeros(num_samples)
            impulse[0] = 1
            impulseResponse = np.zeros(num_samples)
            out_dtype = np.float64

        #Pass the impulse response through the chain of filters
        for f in self.SecondOrderFilters:
            out = np.zeros(num_samples, dtype=out_dtype)
            for i in range(num_samples):
                out[i] = f.filter(int(impulse[i]) if out_dtype == np.int64 else float(impulse[i]))
            impulse = out

        impulseResponse = impulse

        #Create a time axis to return for plotting
        timeAxis = np.linspace(0, 5, num_samples)

        return impulseResponse, timeAxis

    def getFrequencyResponse(self, fs):
        #Get the impulse response
        impulseResponse, tx = self.getImpulseResponse(fs)

        num_samples = fs * 5

        #Take the fourier transform of the impulse response
        frequencyResponse = np.abs(np.fft.fft(impulseResponse))

        #Create a frequency axis to return for plotting
        frequencyAxis = np.linspace(0, fs, num_samples)

        return frequencyResponse, frequencyAxis

    def testResponse(self, fs):
        
        return

if __name__ == "__main__":
    fs = 1000 # Sampling Rate
    fc = 100 # Cutoff Frequency
    order = 2 # filter order
    sos = sc.butter(order, fc, btype='low', fs=fs, output='sos')

    df1_chain = IIR_chain([IIR_form1(sec[0], sec[1], sec[2], sec[4], sec[5]) for sec in sos])
    df2_chain = IIR_chain([IIR_form2(sec[0], sec[1], sec[2], sec[4], sec[5]) for sec in sos])

    df1_impulse, time_axis = df1_chain.getImpulseResponse(fs)
    df2_impulse, _ = df2_chain.getImpulseResponse(fs)

    df1_frequency, freq_axis = df1_chain.getFrequencyResponse(fs)
    df2_frequency, _ = df2_chain.getFrequencyResponse(fs)

    num_samples = len(df1_impulse)
    impulse = np.zeros(num_samples)
    impulse[0] = 1.0
    scipy_impulse = sc.sosfilt(sos, impulse)

    half = num_samples // 2
    nyquist_freqs = freq_axis[:half]
    _, h_scipy = sc.sosfreqz(sos, worN=nyquist_freqs, fs=fs)
    scipy_frequency = np.abs(h_scipy)

    df1_impulse_db = 20 * np.log10(df1_impulse[:half])
    df2_impulse_db = 20 * np.log10(df2_impulse[:half])
    scipy_impulse_db = 20 * np.log10(scipy_impulse[:half])

    df1_frequency_db = 20 * np.log10(df1_impulse[:half])
    df2_frequency_db = 20 * np.log10(df2_impulse[:half])
    scipy_frequency_db = 20 * np.log10(scipy_impulse[:half])

    floor = 1e-12

    plt.figure()
    plt.plot(time_axis[:half], df1_impulse, label = "df1_impulse")
    plt.plot(time_axis[:half], df2_impulse, label = "df2_impulse")
    plt.plot(time_axis[:half], scipy_impulse, label = "df1_impulse")
    plt.show()
