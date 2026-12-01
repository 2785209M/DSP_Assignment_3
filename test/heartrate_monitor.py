class Heartrate_Monitor:
    def __init__(self, fs):
        self.p0 = 0
        self.p1 = 0
        self.p2 = 0
        self.fs = fs

        self.cooldown = 0
        self.indexCounter = 0
        self.heartrate = 0
        

    def getHeartrate(self, x):
        #Add the new sample
        #I considered a buffer here but with length 3 I'm not sure it's worth the overhead?
        self.p0 = self.p1
        self.p1 = self.p2
        self.p2 = x

        #Decrement counter by 1 every sample
        if self.cooldown > 0:
            self.cooldown -= 1

        #if p0 < p1 > p2 then p1 is a local maximum (peak)
        if self.cooldown == 0 and self.p0 < self.p1 > self.p2:

        #if cooldown is 0 and ready for new sample and threshold crossed, detect heartbeat
        if self.cooldown == 0 and self.readyForNewSample == True and self.lopass > self.hipass:
            self.heartrate = int(60.0 * self.fs / self.indexCounter)
            self.indexCounter = 0
            self.cooldown = int(self.fs / (220 / 60))
            self.readyForNewSample = False
            return self.heartrate

        # Otherwise increment sample counter and return current heartrate
        self.indexCounter += 1
        return self.heartrate