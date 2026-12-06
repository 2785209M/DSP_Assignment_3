import time
import numpy as np
from scipy import signal
from IIR_form1 import IIR_form1 as iir1
from IIR_form2 import IIR_form2 as iir2
from IIR_form1_fixedpoint import IIR_form1_fixedpoint as iir1fp

class SpeedTest:
    def __init__(self, fs=1000, fc=100, Q=29, order=2, bandtype="lowpass", N=100_000):
        # Design the filter
        self.fs = fs
        self.fc = fc
        # Convert fc to array in case using pass/stop bands with several cutoffs
        fpython = np.asarray(fc) / (fs / 2)
        self.sos = signal.butter(order, fpython, btype=bandtype, output="sos")

        # Pre-generate a large test signal (100,000 samples = 500s of 200 Hz PPG data)
        self.N = N
        self.Q = Q
        rng = np.random.default_rng(0)
        # Create a numpy array of random floats between 0.0 and 1.0
        self.signal_np = rng.random(N)
        # Convert the numpy array to a python list
        self.sig = self.signal_np.tolist()

    # Helper to time any single-sample filter chain
    def benchmark_chain(self, name, make_stages, samples, runs=5):
        times = []
        for _ in range(runs):
            stages = make_stages()
            is_fp = isinstance(stages[0], iir1fp)

            t0 = time.perf_counter()
            if is_fp:
                samples = [int(round(x * (1 << self.Q))) for x in samples]
                for x in samples:
                    val = x
                    for f in stages:
                        val = f.filter(val)
            else:
                for x in samples:
                    val = x
                    for f in stages:
                        val = f.filter(val)
            
            t1 = time.perf_counter()
            times.append(t1 - t0)

        best = min(times)
        us_per_sample = (best / len(samples)) * 1e6
        print(f"{name:<26} | {best*1000:7.2f} ms total | {us_per_sample:6.3f} µs/sample")

    def testSpeed(self):
        # Run benchmarks
        print(f"Benchmarking {self.N:,} samples (real-time budget at 200 Hz = {1e6/self.fs:.0f} µs/sample)\n")

        self.benchmark_chain(
            "IIR Direct Form 1 (float)",
            lambda: [iir1(row[0], row[1], row[2], row[4], row[5]) for row in self.sos],
            self.sig,
        )

        self.benchmark_chain(
            "IIR Direct Form 2 (float)",
            lambda: [iir2(row[0], row[1], row[2], row[4], row[5]) for row in self.sos],
            self.sig,
        )

        self.benchmark_chain(
            f"IIR Direct Form 1 (Q{self.Q})",
            lambda: [iir1fp(row[0], row[1], row[2], row[4], row[5]) for row in self.sos],
            self.sig,
        )

        # SciPy C-implemented reference
        scipy_times = []
        for _ in range(5):
            t0 = time.perf_counter()
            _ = signal.sosfilt(self.sos, self.signal_np)
            scipy_times.append(time.perf_counter() - t0)
        best_scipy = min(scipy_times)
        print(f"{'SciPy sosfilt (C array)':<26} | {best_scipy*1000:7.2f} ms total | {best_scipy/self.N*1e6:6.3f} µs/sample")

if __name__ == "__main__":
    tester = SpeedTest()
    tester.testSpeed()