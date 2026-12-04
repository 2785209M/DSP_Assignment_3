class Heartrate_Monitor:
    def __init__(self, fs, window_size = 5, min_peak_height = 0.005, reset_time = 3):
        self.p0 = 0
        self.p1 = 0
        self.p2 = 0
        self.fs = fs

        self.cooldown = 0
        self.indexCounter = 0
        self.heartrate = 0
        self.has_first_peak = False

        self.min_peak_height = min_peak_height
        self.min_interval = int(fs * 60 / 220)
        self.max_interval = int(fs * 60 / 40)

        # Number of iterations to wait before resetting the buffer
        self.reset_samples = int(reset_time * fs)

        # Circular Buffer for inter-beat intervals
        self.window_size = window_size
        self.interval_buffer = [0] * window_size
        self.buf_index = 0
        self.buf_count = 0
        self.interval_sum = 0
        

    def getHeartrate(self, x):
        #Add the new sample
        self.p0 = self.p1
        self.p1 = self.p2
        self.p2 = x

        self.indexCounter += 1

        #Decrement counter by 1 every sample
        if self.cooldown > 0:
            self.cooldown -= 1

        #if p0 < p1 > p2 then p1 is a local maximum (peak)
        if self.cooldown == 0 and self.p0 < self.p1 > self.p2 and self.p1 > self.min_peak_height:

            if not self.has_first_peak:
                self.has_first_peak = True

            elif self.min_interval <= self.indexCounter <= self.max_interval:
                # Update running sum with new interval time
                self.interval_sum -= self.interval_buffer[self.buf_index]
                self.interval_sum += self.indexCounter
                # Replace the oldest value in the buffer with the newest
                self.interval_buffer[self.buf_index] = self.indexCounter
                

                # If buf_index = window_size, wrap back around to zero
                self.buf_index = (self.buf_index + 1) % self.window_size
                # buf_count keeps track of how many slots in the buffer have been filled
                if self.buf_count < self.window_size:
                    self.buf_count += 1

                # Calculate the average from the last 5 samples
                average_interval = self.interval_sum / self.buf_count
                # calculate heartrate using the average
                self.heartrate = int(round(60.0 * self.fs / average_interval))

            #reset index counter
            self.indexCounter = 0
            #cooldown limits heartrate to 220bpm for fs
            self.cooldown = self.min_interval

        # Reset everything
        if self.indexCounter > self.reset_samples:
            self.heartrate = 0
            self.buf_count = 0
            self.buf_index = 0
            self.interval_sum = 0
            self.has_first_peak = False
            self.interval_buffer = [0] * self.window_size
            self.indexCounter = 0

        #and return current heartrate
        return self.heartrate