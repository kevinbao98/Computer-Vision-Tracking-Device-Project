import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.lines import Line2D
import pyautogui
import numpy as np
import pandas as pd
import threading

class Plotter:
    def __init__(self, ax, maxt=2, dt=0.01): # maxt is the maximum time window for the plot, dt is the time step for the animation
        screenWidth, screenHeight = pyautogui.size()
        self.Kp = 0
        self.Ki = 0
        self.Kd = 0
        self.latest = (0, 0, 0) # Initialize latest PID values to (0, 0, 0), will be used in updates
    
        self.ax = ax
        self.dt = dt
        self.maxt = maxt # maximum time window for the plot
        self.tdata = [0] # time data list initialized with 0
        self.Pdata = [0] # x data list initialized with 0   
        self.Idata = [0] # y data list initialized with 0
        self.Ddata = [0] # z data list initialized with 0
        self.x_line = Line2D(self.tdata, self.Pdata, color='blue') # create a line object with the initial data
        self.y_line = Line2D(self.tdata, self.Idata, color='red') # create a line object with the initial data
        self.ax.add_line(self.x_line) # add the line to the axes
        self.ax.add_line(self.y_line) # add the line to the axes
        self.ax.set_ylim(-.1, screenWidth + 100)
        self.ax.set_xlim(0, self.maxt)
        self.ax.set_xlabel('time (s)')
        self.ax.set_ylabel('Mouse X position (pixels)')

    def update(self, pid_values):
        """
        TO DO:
        - Add functionality to save the recorded mouse positions to an Excel file after the animation ends to include all recorded positions at all times.
        """
        P, I, D = pid_values
        lastt = self.tdata[-1]
        
        if lastt >= self.tdata[0] + self.maxt:  # reset the arrays for the next time window
            self.ax.set_xlim(0, self.maxt + self.maxt)
            self.ax.figure.canvas.draw()

        # This slightly more complex calculation avoids floating-point issues
        # from just repeatedly adding `self.dt` to the previous value.
        t = self.tdata[0] + len(self.tdata) * self.dt

        self.tdata.append(t)
        self.Pdata.append(P)
        self.Idata.append(I)
        self.Ddata.append(D)
        self.x_line.set_data(self.tdata, self.Pdata)
        return self.x_line, self.y_line,
    
    def pid_data_generator(self):
        """Generator function to yield the current PID values."""
        while True:
            yield self.latest
    
    def save_data(self, filename="PID Values.xlsx"):
        """Save the recorded mouse positions to an Excel file."""
        data = {
            "Time (s)": self.tdata,
            "P": self.Pdata,
            "I": self.Idata,
            "D": self.Ddata
        }
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"Data saved to {filename}") 


