import re
import pandas as pd

def preprocess(data):

    # remove hidden characters
    data = data.replace('\u202F',' ').replace('\u200E','')

    # split messages
    pattern = r'\[\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}:\d{2}\s(?:AM|PM)\]'
    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    dates = [d[1:-1] for d in dates]

    df = pd.DataFrame({'date_time': dates, 'message': messages})

    # convert datetime
    df['date_time'] = pd.to_datetime(df['date_time'], format='%d/%m/%y, %I:%M:%S %p')

    # split user
    users = []
    messages_clean = []
    for msg in df['message']:
        entry = msg.split(': ',1)
        if len(entry) == 2:
            users.append(entry[0])
            messages_clean.append(entry[1])
        else:
            users.append('group_notification')
            messages_clean.append(entry[0])

    df['user'] = users
    df['message'] = messages_clean

    # -------- ADD THESE (MISSING IN YOUR APP) --------
    df['date'] = df['date_time'].dt.date
    df['year'] = df['date_time'].dt.year
    df['month_num'] = df['date_time'].dt.month
    df['month'] = df['date_time'].dt.month_name()
    df['day'] = df['date_time'].dt.day
    df['day_name'] = df['date_time'].dt.day_name()
    df['hour'] = df['date_time'].dt.hour
    df['minute'] = df['date_time'].dt.minute

    return df
