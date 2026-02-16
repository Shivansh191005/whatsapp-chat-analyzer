import streamlit as st
import preprocessor
from urlextract import URLExtract
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import re
from collections import Counter
import pandas as pd
import emoji
plt.style.use("dark_background")

st.set_page_config(
    page_title="WhatsApp Analyzer",
    page_icon="💬",
    layout="wide"
)

st.markdown("""
<h1 style='text-align: center; color: #25D366;'>📊 WhatsApp Chat Analyzer</h1>
<p style='text-align: center;'>Analyze chat behaviour, activity patterns & communication insights</p>
""", unsafe_allow_html=True)

st.divider()

st.sidebar.header("📁 Upload Chat File")
st.sidebar.write("Export chat from WhatsApp → Without Media")

uploaded_file = st.sidebar.file_uploader("Upload .txt file", type=["txt"])

# FILE MUST EXIST FIRST
if uploaded_file is not None:

    data = uploaded_file.getvalue().decode("utf-8")
    df = preprocessor.preprocess(data)

    # BUTTON INSIDE
    if st.sidebar.button("Show Analysis"):

        # ---------------- TOP STATS ----------------
        num_messages = df.shape[0]

        words = []
        for msg in df['message']:
            words.extend(msg.split())
        num_words = len(words)

        num_media = df[df['message'] == '<Media omitted>\n'].shape[0]

        extract = URLExtract()
        links = []
        for msg in df['message']:
            links.extend(extract.find_urls(msg))
        num_links = len(links)

        st.title("Top Statistics")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("💬 Messages", num_messages)
        col2.metric("📝 Words", num_words)
        col3.metric("📷 Media", num_media)
        col4.metric("🔗 Links", num_links)

        st.divider()

        # ---------------- MOST ACTIVE USERS ----------------
        st.title("Most Active Users")
        # remove system messages
        temp = df[df['user'] != 'group_notification']

        user_counts = temp['user'].value_counts()

        fig, ax = plt.subplots(figsize=(10,5))
        ax.bar(user_counts.index, user_counts.values)
        plt.xticks(rotation=45)
        st.pyplot(fig, use_container_width=True)

        st.divider()

        # ---------------- WORDCLOUD ----------------
        st.title("WordCloud")

        # remove system messages
        temp = df[df['user'] != 'group_notification']
        temp = temp[temp['message'] != '<Media omitted>\n']

        # common whatsapp useless words
        stop_words = set([
            'omitted','media','message','deleted','missed','call',
            'voice','video','image','sticker','gif','document','system',
            'null','https','http'
        ])

        import re
        text = ""

        for msg in temp['message']:
            msg = msg.lower()

            # remove links
            msg = re.sub(r'http\S+', '', msg)

            # remove special chars
            msg = re.sub(r'[^a-zA-Z\s]', ' ', msg)

            for word in msg.split():
                if word not in stop_words and len(word) > 2:
                    text += word + " "

        from wordcloud import WordCloud
        wc = WordCloud(width=800, height=400, background_color='white')
        wordcloud = wc.generate(text)

        fig, ax = plt.subplots(figsize=(10,5))
        ax.imshow(wordcloud)
        ax.axis("off")

        st.pyplot(fig, use_container_width=True)

        st.divider()


        # ---------------- MOST COMMON WORDS ----------------
        st.title("Most Common Words")
        stop_words = {'the','a','an','to','for','of','and','is','in','on','at','this','that','it',
                      'omitted','media','message','deleted','missed','call'}

        words = []
        for msg in temp['message']:
            msg = re.sub(r'[^a-zA-Z\s]', ' ', msg.lower())
            for word in msg.split():
                if word not in stop_words:
                    words.append(word)

        common_df = pd.DataFrame(Counter(words).most_common(20), columns=['word','count'])
        fig, ax = plt.subplots(figsize=(10,5))
        ax.barh(common_df['word'], common_df['count'])
        ax.invert_yaxis()
        st.pyplot(fig, use_container_width=True)

        st.divider()

        # ---------------- EMOJI ANALYSIS ----------------
        st.title("Emoji Analysis")

        emojis = []
        for msg in df['message']:
            for char in msg:
                if char in emoji.EMOJI_DATA:
                    emojis.append(char)

        emoji_df = pd.DataFrame(Counter(emojis).most_common(10), columns=['emoji','count'])

        st.subheader("Top Emojis")

        cols = st.columns(5)

        for i in range(len(emoji_df)):
            with cols[i % 5]:
                st.markdown(f"{emoji_df.iloc[i]['emoji']}  x {emoji_df.iloc[i]['count']}")

        fig, ax = plt.subplots(figsize=(5,5))
        ax.pie(emoji_df['count'], autopct="%0.2f%%")
        st.pyplot(fig, use_container_width=True)

        st.title("Monthly Timeline")
        st.divider()

        # group messages per month
        timeline = df.groupby(['year','month_num','month']).count()['message'].reset_index()

        # create label (Jan-2024)
        time = []
        for i in range(timeline.shape[0]):
            label = timeline['month'][i] + "-" + str(timeline['year'][i])
            time.append(label)

        timeline['time'] = time

        # plot
        fig, ax = plt.subplots(figsize=(12,5))
        ax.plot(timeline['time'], timeline['message'])

        plt.xticks(rotation=45)
        plt.xlabel("Month")
        plt.ylabel("Messages")

        st.pyplot(fig, use_container_width=True)

        st.title("Daily Timeline")
        st.divider()

        # messages per day
        daily_timeline = df.groupby('date').count()['message'].reset_index()

        # plot
        fig, ax = plt.subplots(figsize=(12,5))
        ax.plot(daily_timeline['date'], daily_timeline['message'])

        plt.xlabel("Date")
        plt.ylabel("Messages")

        st.pyplot(fig, use_container_width=True)

        st.title("Most Active Day")

        day_activity = df['day_name'].value_counts()

        fig, ax = plt.subplots(figsize=(8,4))
        ax.bar(day_activity.index, day_activity.values)

        plt.xticks(rotation=45)
        plt.xlabel("Day")
        plt.ylabel("Messages")

        st.pyplot(fig, use_container_width=True)

        st.title("Most Active Month")

        month_activity = df['month'].value_counts()

        fig, ax = plt.subplots(figsize=(8,4))
        ax.bar(month_activity.index, month_activity.values)

        plt.xticks(rotation=45)
        plt.xlabel("Month")
        plt.ylabel("Messages")

        st.pyplot(fig, use_container_width=True)

        import seaborn as sns

        st.title("Weekly Activity Heatmap")
        st.divider()

        # create period column (safety — streamlit reruns)
        period = []
        for hour in df['hour']:
            if hour == 23:
                period.append("23-00")
            elif hour == 0:
                period.append("00-1")
            else:
                period.append(str(hour) + "-" + str(hour+1))

        df['period'] = period

        # pivot table
        pivot = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

        # correct day order
        order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
        pivot = pivot.reindex(order)

        # plot heatmap
        fig, ax = plt.subplots(figsize=(18,6))
        sns.heatmap(pivot, ax=ax)

        st.pyplot(fig, use_container_width=True)




