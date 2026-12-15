import math
import random
from collections import deque

G = 9.81
C_RR = .015 #roll coeff

#making it "breakable"
SENSOR_LAG = .15 #in s
ACTUATOR_LAG = .25 #in s
NOISE_STD = .02 #m/s speed sensor noise to break d

class PID():

    def __init__(self):
        self.KP, self.KI, self.KD = 0.5, 0.15, 0.05#PID gains
        self.TARGET = 25.0 #target speed  m/s
        self.DT = 1 / 60 #time step s

        self.MASS = 1200.0 #mass of the car kg               
        self.MAX_ENGINE = 15000.0 #engine force N           
        self.MAX_BRAKE = 10000.0 #brake force N          
        self.DRAG = 0.42 #drag coefficient (N/(m/s)^2) 

        self.delay_frames = max(1, round(SENSOR_LAG / self.DT))
        self.reset()

    def reset(self):
        self.speed = 0.0
        self.integral = 0.0
        self.prev_meas = 0.0
        self.actual = 0.0
        self.throttle = 0.0
        self.brake = 0.0
        self.speed_hist = deque([0.0] * self.delay_frames, maxlen=self.delay_frames)

    def measure(self):
        self.speed_hist.append(self.speed)
        return self.speed_hist[0] +random.gauss(0, NOISE_STD)

    def set_gains(self, kp, ki, kd):
        #for when controller change the PID
        self.KP = kp
        self.KI = ki
        self.KD = kd   

    def update(self, theta =0.0):
        self.pid()
        self.car_step(self.throttle, self.brake, theta)
        return self.speed

    def car_step(self, throttle, brake, theta = 0.0):
        """theta: slope angle in radians, positive = uphill."""
        f_roll = C_RR * self.MASS * G * math.cos(theta) if self.speed > 0 else 0.0
        force = (throttle * self.MAX_ENGINE
                 - brake * self.MAX_BRAKE
                 - self.DRAG * self.speed ** 2
                 - f_roll
                 - self.MASS * G * math.sin(theta))
        self.speed = max(self.speed + force / self.MASS * self.DT, 0.0)

    def pid(self):
        meas = self.measure()
        error = self.TARGET - meas
        derivative = -(meas - self.prev_meas) / self.DT  
        self.prev_meas = meas

        output = self.KP * error + self.KI * self.integral + self.KD * derivative
        if abs(output) < 1.0:                   
            self.integral += error * self.DT  
        cmd = max(-1.0, min(1.0, output))

        alpha = self.DT / (ACTUATOR_LAG + self.DT)
        self.actual += alpha * (cmd - self.actual)
        self.throttle, self.brake = min(1.0, max(self.actual, 0.0)), min(max(-self.actual, 0.0), 1.0)
