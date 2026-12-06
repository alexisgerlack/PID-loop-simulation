
KP, KI, KD = 0.5, 0.15, 0.05#PID gains
TARGET = 25.0 #target speed  m/s
DT = 1 / 60 #time step s

MASS = 1200.0 #mass of the car kg               
MAX_ENGINE = 4000.0 #engine force N           
MAX_BRAKE = 8000.0 #brake force N          
DRAG = 0.42 #drag coefficient (N/(m/s)^2)             


def car_step(speed, throttle, brake):
    force = throttle * MAX_ENGINE - brake * MAX_BRAKE - DRAG * speed ** 2
    speed += force / MASS * DT
    return max(speed, 0.0)

integral = 0.0
prev_speed = 0.0


def pid(speed):
    global integral, prev_speed
    error = TARGET - speed
    derivative = -(speed - prev_speed) / DT  
    prev_speed = speed

    output = KP * error + KI * integral + KD * derivative
    if abs(output) < 1.0:                   
        integral += error * DT               
    output = max(-1.0, min(1.0, output))      
    return max(output, 0.0), max(-output, 0.0)  

speed = 0.0
for step in range(60 * 30):            
    throttle, brake = pid(speed)
    speed = car_step(speed, throttle, brake)
    if step % 60 == 0:                  
        print(f"t={step * DT:4.0f}s  speed={speed:5.2f}  "
              f"throttle={throttle:.2f}  brake={brake:.2f}")