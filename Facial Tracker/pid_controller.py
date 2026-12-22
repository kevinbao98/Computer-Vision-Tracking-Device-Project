import wifi_servo_transmitter as transmitter

'''
If error > 0, the target is on the left side, so turn clockwise (< 90 is counterclock wise)
If error < 0, the target is on the right side, so turn counter clockwise (> 90 is counterclock wise)
'''
class PIDController:
    def __init__(self, Kp, Ki, Kd):
        self.Kp = Kp
        self.Ki = Ki 
        self.Kd = Kd
        self.previous_error = 0.0
        self.integral = 0.0

    def update(self, error_x, error_y):
        # Proportional term
        Px = 90 + self.Kp * error_x

        # # Integral term
        self.integral += error_x
        Ix = self.Ki * self.integral
        
        # # Derivative term
        Dx = self.Kd * (error_x - self.previous_error)
        
        # Update previous error
        self.previous_error = error_x
           
        # Sending command to ESP32 to control the servo
        return Px, Ix, Dx 