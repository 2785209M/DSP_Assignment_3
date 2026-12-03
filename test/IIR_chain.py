import numpy as np
import scipy.signal as sc
from IIR_form1 import IIR_form1
from IIR_form2 import IIR_form2
import matplotlib.pyplot as plt
from IIR_form1_fixedpoint import IIR_form1_fixedpoint as iirfp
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
        if isinstance(self.SecondOrderFilters[0], iirfp):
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

        if isinstance(self.SecondOrderFilters[0], iirfp):
            impulseResponse = impulseResponse / (1 << self.SecondOrderFilters[0].Q)

        #Take the fourier transform of the impulse response
        frequencyResponse = np.abs(np.fft.fft(impulseResponse))

        #Create a frequency axis to return for plotting
        frequencyAxis = np.linspace(0, fs, num_samples)

        return frequencyResponse, frequencyAxis

    def testResponse(self, fs):
        
        return


if __name__ == "__main__":
    # UNIT TESTS:

    fs = 1000 # Sampling Rate
    fc = 100 # Cutoff Frequency
    order = 2 # filter order
    Q = 29 # Scaling Factor for fixed point
    sos = sc.butter(order, fc, btype="low", fs=fs, output="sos")

    form1_filter = [IIR_form1(sec[0], sec[1], sec[2], sec[4], sec[5]) for sec in sos]
    form2_filter = [IIR_form2(sec[0], sec[1], sec[2], sec[4], sec[5]) for sec in sos]
    form1_fixedpoint_filter = [iirfp(sec[0], sec[1], sec[2], sec[4], sec[5], Q) for sec in sos]

    df1_chain = IIR_chain(form1_filter)
    df2_chain = IIR_chain(form2_filter)
    df1_fp_chain = IIR_chain(form1_fixedpoint_filter)

    df1_impulse_data, time_axis = df1_chain.getImpulseResponse(fs)
    df2_impulse_data, _ = df2_chain.getImpulseResponse(fs)
    df1_fp_impulse_data, _ = df1_fp_chain.getImpulseResponse(fs)
    df1_fp_impulse_data = df1_fp_impulse_data / (1 << Q)

    df1_frequency_data, freq_axis = df1_chain.getFrequencyResponse(fs)
    df2_frequency_data, _ = df2_chain.getFrequencyResponse(fs)
    df1_fp_frequency_data, _ = df1_fp_chain.getFrequencyResponse(fs)

    num_samples = len(df1_impulse_data)
    impulse = np.zeros(num_samples)
    impulse[0] = 1.0
    scipy_impulse = sc.sosfilt(sos, impulse)

    half = num_samples // 2
    nyquist_freqs = freq_axis[:half]

    _, h_scipy = sc.sosfreqz(sos, worN=nyquist_freqs, fs=fs)
    scipy_frequency = np.abs(h_scipy)

    floor = 1e-12
    df1_impulse_db = 20 * np.log10(np.abs(df1_impulse_data[:half]) + floor)
    df2_impulse_db = 20 * np.log10(np.abs(df2_impulse_data[:half]) + floor)
    df1_fp_impulse_db = 20 * np.log10(np.abs(df1_fp_impulse_data[:half]) + floor)
    scipy_impulse_db = 20 * np.log10(np.abs(scipy_impulse[:half]) + floor)

    df1_frequency_db = 20 * np.log10(df1_frequency_data[:half] + floor)
    df2_frequency_db = 20 * np.log10(df2_frequency_data[:half] + floor)
    df1_fp_frequency_db = 20 * np.log10(df1_fp_frequency_data[:half] + floor)
    scipy_frequency_db = 20 * np.log10(scipy_frequency + floor)

    
    # 1. Impulse Response Comparison (zoomed into first 100 samples) (Magnitude in dB)
    zoom = 100
    plt.figure(figsize=(10, 4))
    plt.plot(time_axis[:zoom], scipy_impulse_db[:zoom], label="SciPy", linewidth=3, alpha=0.5)
    plt.plot(time_axis[:zoom], df1_impulse_db[:zoom], '--', label="DF1")
    plt.plot(time_axis[:zoom], df2_impulse_db[:zoom], ':', label="DF2")
    plt.plot(time_axis[:zoom], df1_fp_impulse_db[:zoom], '-.', label="DF1_fixedpoint")
    plt.title("Impulse Response (First 100 Samples)")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.legend()
    plt.grid(True)

    # 2. Frequency Response Comparison (Magnitude in dB)
    plt.figure(figsize=(10, 4))
    plt.plot(nyquist_freqs, scipy_frequency_db, label="SciPy", linewidth=3, alpha=0.5)
    plt.plot(nyquist_freqs, df1_frequency_db, '--', label="DF1")
    plt.plot(nyquist_freqs, df2_frequency_db, ':', label="DF2")
    plt.plot(nyquist_freqs, df1_fp_frequency_db, '-.', label="DF1_fixedpoint")
    plt.title("Frequency Response")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Magnitude (dB)")
    plt.legend()
    plt.grid(True)

    plt.show()