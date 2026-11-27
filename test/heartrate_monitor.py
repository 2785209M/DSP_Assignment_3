class Heartrate_Monitor:
    def __init__(self, fs):
        self.hipass = 0
        self.lopass = 0
        self.cooldown = 0
        self.indexCounter = 0
        self.heartrate = 0
        self.fs = fs
        self.readyForNewSample = False

    def getHeartrate(self, x, y):
        #Add the new sample
        #I considered a buffer here but with length 3 I'm not sure it's worth the overhead?
        self.lopass = x
        self.hipass = y

        #Decrement counter by 1 every sample
        if self.cooldown > 0:
            self.cooldown -= 1

        #if lopass crosses threshold then ready for new sample
        if self.lopass < self.hipass:
            self.readyForNewSample = True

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