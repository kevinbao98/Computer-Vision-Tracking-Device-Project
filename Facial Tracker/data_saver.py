import pandas
import time
from datetime import datetime

def save_data_to_csv(tdata, xdata, ydata, Pdata, Idata, Ddata, error_x_data, error_y_data, output_data):
    # Create a DataFrame from the data lists
    data = {
        'Time': tdata,
        'X Position': xdata,
        'Y Position': ydata,
        'P Output': Pdata,
        'I Output': Idata,
        'D Output': Ddata,
        'Error X': error_x_data,
        'Error Y': error_y_data,
        'Output': output_data   
    }
    filename = f'face_tracking_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    df = pandas.DataFrame(data)
    df.to_excel(filename, index=False)