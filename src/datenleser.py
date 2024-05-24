from ast import Index
from logging import info


# Daten mit Pandas einlesen
youtube_data = pd.read_parquet('/Users/Admin/Downloads/youtube_trend_videos.parquet')
# Anzeigen der ersten 5 Zeilen des DataFrames
youtube_data.head()

# Umwandlung von Datums- und Zeitangaben in den Datentyp datetime. Dies ermöglicht die Durchführung von Datums- und Zeitoperationen. Dies erzeugt keine neuen Attribute, sondern ändert nur den Datentyp der vorhandenen Attribute.
youtube_data[['created', 'published_at', 'modified_at']] = youtube_data[
    ['created', 'published_at', 'modified_at']].apply(pd.to_datetime)
# Berechnung der Zeitdifferenz zwischen 'modified_at' und 'created' in Stunden. Dies zeigt, wie lange ein Video gebraucht hat, um in die Trends zu kommen.
youtube_data['trend_time_hours'] = (youtube_data['modified_at'] - youtube_data['created']) / pd.Timedelta(hours=1)
# Extrahiert den Wochentag (als Zahl von 0 bis 6, wobei 0 für Montag steht) aus dem 'created' Datum.
youtube_data['weekday'] = youtube_data['created'].dt.weekday
# Berechnung der Zeitdifferenz zwischen 'created' und 'published_at' in Stunden.
youtube_data['hours_until_trend'] = (youtube_data['created'] - youtube_data['published_at']) / pd.Timedelta(hours=1)
# Berechnung des Wachstums der Likes eines Videos, indem die Differenz zwischen dem letzten und dem ersten Wert in der 'likes'-Liste berechnet wird.
youtube_data['likes_growth'] = youtube_data['likes'].apply(
    lambda x: x[-1] - x[0] if x[0] is not None and x[-1] is not None else None)
# Berechnung des Wachstums der Likes eines Videos pro Stunde, indem das gesamte Likes-Wachstum durch die Anzahl der Stunden, die das Video benötigt hat, um in die Trends zu kommen, geteilt wird.
youtube_data['likes_growth/hour'] = youtube_data['likes_growth'] / youtube_data['trend_time_hours']
# Extrahiert den ersten Rang eines Videos aus der 'rank'-Liste.
youtube_data['first_rank'] = youtube_data['rank'].apply(lambda x: x[0])
# Extrahiert den besten (niedrigsten) Rang eines Videos aus der 'rank'-Liste.
youtube_data['best_rank'] = youtube_data['rank'].apply(lambda x: min(x))
# Berechnet das Wachstum der Views eines Videos, indem die Differenz zwischen dem letzten und dem ersten Wert in der 'views'-Liste berechnet wird.
youtube_data['views_growth'] = youtube_data['views'].apply(
    lambda x: x[-1] - x[0] if x[0] is not None and x[-1] is not None else None)
# Berechnet das Wachstum der Views eines Videos pro Stunde, indem das gesamte Views-Wachstum durch die Anzahl der Stunden, die das Video benötigt hat, um in die Trends zu kommen, geteilt wird.
youtube_data['views_growth/hour'] = youtube_data['views_growth'] / youtube_data['trend_time_hours']

# Erstellen neuer Spalten für die aktuellsten Werte von Titel, Views, Likes, Dislikes und Kommentaren
youtube_data['title'] = youtube_data['title'].apply(lambda x: x[-1])  # Die Titel-Spalte wird überschrieben
youtube_data['views_cleaned'] = youtube_data['views'].apply(lambda x: x[-1])
youtube_data['likes_cleaned'] = youtube_data['likes'].apply(lambda x: x[-1])
youtube_data['dislikes_cleaned'] = youtube_data['dislikes'].apply(lambda x: x[-1])
youtube_data['comments_cleaned'] = youtube_data['comments'].apply(lambda x: x[-1])
#%%
# Spaltennamen anzeigen
youtube_data.columns

Index(['_id', 'created', 'published_at', 'modified_at', 'channel',
       'channel_id', 'rank', 'title', 'tags', 'category', 'description',
       'likes', 'dislikes', 'comments', 'views', 'duration', 'audio_language',
       'text_language', 'caption', 'licensed_content', 'projection',
       'trend_time_hours', 'weekday', 'hours_until_trend', 'likes_growth',
       'likes_growth/hour', 'first_rank', 'best_rank', 'views_growth',
       'views_growth/hour', 'views_cleaned', 'likes_cleaned',
       'dislikes_cleaned', 'comments_cleaned'],
      dtype='object')

youtube_data.head()

#%% md
youtube_data.info()
#%% md

missing_values = youtube_data.isnull().sum()
print(missing_values)

print(youtube_data[youtube_data['likes_growth'].isnull()])
print(youtube_data['text_language'].fillna('').apply(lambda x: x[0:2]).value_counts(ascending=False))

youtube_data = youtube_data.drop(
    ['_id', 'created', 'modified_at', 'channel_id', 'rank', 'tags', 'description', 'likes', 'dislikes', 'comments',
     'views', 'text_language', 'audio_language'], axis=1)

youtube_data = youtube_data.dropna()
print(youtube_data);

category_mapping = {
    1: "Film & Animation",
    2: "Autos & Vehicles",
    10: "Music",
    15: "Pets & Animals",
    17: "Sports",
    18: "Short Movies",
    19: "Travel & Events",
    20: "Gaming",
    21: "Videoblogging",
    22: "People & Blogs",
    23: "Comedy",
    24: "Entertainment",
    25: "News & Politics",
    26: "Howto & Style",
    27: "Education",
    28: "Science & Technology",
    29: "Nonprofits & Activism",
    30: "Movies",
    31: "Anime/Animation",
    32: "Action/Adventure",
    33: "Classics",
    34: "Comedy",
    35: "Documentary",
    36: "Drama",
    37: "Family",
    38: "Foreign",
    39: "Horror",
    40: "Sci-Fi/Fantasy",
    41: "Thriller",
    42: "Shorts",
    43: "Shows",
    44: "Trailers"
}

# Mapping der Kategorien
youtube_data['category_name'] = youtube_data['category'].map(category_mapping)
#%% md

youtube_data = youtube_data.drop(['category'], axis=1)
youtube_data.head()

video_counts = youtube_data['category_name'].value_counts()
print(video_counts)

plt.figure(figsize=(10, 6))

fig, ax = plt.subplots()

categories = video_counts.index
values = video_counts.values

bars = ax.bar(categories, values, color='grey')

for bar, category in zip(bars, categories):
    if category == 'Gaming':
        bar.set_color('green')

ax.set_title('Anzahl der Videos pro Kategorie')
ax.set_xlabel('Kategorie')
ax.set_ylabel('Anzahl der Videos')

plt.xticks(rotation=90)

plt.subplots_adjust(bottom=0.45)


plt.show()

gaming_data = youtube_data.loc[youtube_data['category_name'] == 'Gaming'].copy()
print(gaming_data.head())


sns.histplot(gaming_data['views_cleaned'], bins=15, color='blue', kde=True)
plt.title('Verteilung der Views für Gaming-Videos')
plt.xlabel('Views')
plt.ylabel('Anzahl der Videos')
plt.show()

sns.histplot(gaming_data['likes_cleaned'], bins=15, color='green', kde=True)
plt.title('Verteilung der Likes für Gaming-Videos')
plt.xlabel('Likes')
plt.ylabel('Anzahl der Videos')
plt.show()

channel_performance = gaming_data.groupby('channel').agg({'views_cleaned': 'mean', 'likes_cleaned': 'mean'})

top_channels = channel_performance.sort_values('views_cleaned', ascending=False).head(10)

fig, ax1 = plt.subplots()

sns.barplot(x=top_channels.index, y=top_channels['views_cleaned']/1e6, color='blue', ax=ax1)

ax2 = ax1.twinx()

sns.lineplot(x=top_channels.index, y=top_channels['likes_cleaned']/1e3, color='red', ax=ax2)

ax1.set_xticks(range(len(top_channels.index)))

ax1.set_xticklabels(top_channels.index, rotation=90)

ax1.set_title('Top 10 Kanäle nach durchschnittlichen Aufrufen und Likes')
ax1.set_xlabel('Kanal')
ax1.set_ylabel('Durchschnittliche Aufrufe (in Mio)')
ax2.set_ylabel('Durchschnittliche Likes (in Tsd)')

plt.show()

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt



# Define bins for video duration
bins = list(range(0, 55, 5)) + [float('inf')]
labels = [f'{i}-{i+5}' for i in range(0, 50, 5)] + ['50+']
youtube_data['duration_bins'] = pd.cut(youtube_data['duration'], bins=bins, labels=labels, right=False)

# Calculate average views for each bin
average_views = youtube_data.groupby('duration_bins').agg({'views_cleaned': 'mean'})

# Plot average views as bar plot
plt.figure(figsize=(10, 6))
sns.barplot(x=average_views.index, y=average_views['views_cleaned']/1e6, color='blue')
plt.title('Durchschnittliche Aufrufe pro Videolänge')
plt.xlabel('Videolänge (in Minuten)')
plt.ylabel('Durchschnittliche Aufrufe (in Mio)')
plt.xticks(rotation=90)
plt.show()

from ast import Index
from logging import info

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
# Daten mit Pandas einlesen
youtube_data = pd.read_parquet('/Users/Admin/Downloads/youtube_trend_videos.parquet')
# Anzeigen der ersten 5 Zeilen des DataFrames
youtube_data.head()

# Umwandlung von Datums- und Zeitangaben in den Datentyp datetime. Dies ermöglicht die Durchführung von Datums- und Zeitoperationen. Dies erzeugt keine neuen Attribute, sondern ändert nur den Datentyp der vorhandenen Attribute.
youtube_data[['created', 'published_at', 'modified_at']] = youtube_data[
    ['created', 'published_at', 'modified_at']].apply(pd.to_datetime)
# Berechnung der Zeitdifferenz zwischen 'modified_at' und 'created' in Stunden. Dies zeigt, wie lange ein Video gebraucht hat, um in die Trends zu kommen.
youtube_data['trend_time_hours'] = (youtube_data['modified_at'] - youtube_data['created']) / pd.Timedelta(hours=1)
# Extrahiert den Wochentag (als Zahl von 0 bis 6, wobei 0 für Montag steht) aus dem 'created' Datum.
youtube_data['weekday'] = youtube_data['created'].dt.weekday
# Berechnung der Zeitdifferenz zwischen 'created' und 'published_at' in Stunden.
youtube_data['hours_until_trend'] = (youtube_data['created'] - youtube_data['published_at']) / pd.Timedelta(hours=1)
# Berechnung des Wachstums der Likes eines Videos, indem die Differenz zwischen dem letzten und dem ersten Wert in der 'likes'-Liste berechnet wird.
youtube_data['likes_growth'] = youtube_data['likes'].apply(
    lambda x: x[-1] - x[0] if x[0] is not None and x[-1] is not None else None)
# Berechnung des Wachstums der Likes eines Videos pro Stunde, indem das gesamte Likes-Wachstum durch die Anzahl der Stunden, die das Video benötigt hat, um in die Trends zu kommen, geteilt wird.
youtube_data['likes_growth/hour'] = youtube_data['likes_growth'] / youtube_data['trend_time_hours']
# Extrahiert den ersten Rang eines Videos aus der 'rank'-Liste.
youtube_data['first_rank'] = youtube_data['rank'].apply(lambda x: x[0])
# Extrahiert den besten (niedrigsten) Rang eines Videos aus der 'rank'-Liste.
youtube_data['best_rank'] = youtube_data['rank'].apply(lambda x: min(x))
# Berechnet das Wachstum der Views eines Videos, indem die Differenz zwischen dem letzten und dem ersten Wert in der 'views'-Liste berechnet wird.
youtube_data['views_growth'] = youtube_data['views'].apply(
    lambda x: x[-1] - x[0] if x[0] is not None and x[-1] is not None else None)
# Berechnet das Wachstum der Views eines Videos pro Stunde, indem das gesamte Views-Wachstum durch die Anzahl der Stunden, die das Video benötigt hat, um in die Trends zu kommen, geteilt wird.
youtube_data['views_growth/hour'] = youtube_data['views_growth'] / youtube_data['trend_time_hours']

# Erstellen neuer Spalten für die aktuellsten Werte von Titel, Views, Likes, Dislikes und Kommentaren
youtube_data['title'] = youtube_data['title'].apply(lambda x: x[-1])  # Die Titel-Spalte wird überschrieben
youtube_data['views_cleaned'] = youtube_data['views'].apply(lambda x: x[-1])
youtube_data['likes_cleaned'] = youtube_data['likes'].apply(lambda x: x[-1])
youtube_data['dislikes_cleaned'] = youtube_data['dislikes'].apply(lambda x: x[-1])
youtube_data['comments_cleaned'] = youtube_data['comments'].apply(lambda x: x[-1])
#%%
# Spaltennamen anzeigen
youtube_data.columns

Index(['_id', 'created', 'published_at', 'modified_at', 'channel',
       'channel_id', 'rank', 'title', 'tags', 'category', 'description',
       'likes', 'dislikes', 'comments', 'views', 'duration', 'audio_language',
       'text_language', 'caption', 'licensed_content', 'projection',
       'trend_time_hours', 'weekday', 'hours_until_trend', 'likes_growth',
       'likes_growth/hour', 'first_rank', 'best_rank', 'views_growth',
       'views_growth/hour', 'views_cleaned', 'likes_cleaned',
       'dislikes_cleaned', 'comments_cleaned'],
      dtype='object')

youtube_data.head()

#%% md
youtube_data.info()
#%% md

missing_values = youtube_data.isnull().sum()
print(missing_values)

print(youtube_data[youtube_data['likes_growth'].isnull()])
print(youtube_data['text_language'].fillna('').apply(lambda x: x[0:2]).value_counts(ascending=False))

youtube_data = youtube_data.drop(
    ['_id', 'created', 'modified_at', 'channel_id', 'rank', 'tags', 'description', 'likes', 'dislikes', 'comments',
     'views', 'text_language', 'audio_language'], axis=1)

youtube_data = youtube_data.dropna()
print(youtube_data);

category_mapping = {
    1: "Film & Animation",
    2: "Autos & Vehicles",
    10: "Music",
    15: "Pets & Animals",
    17: "Sports",
    18: "Short Movies",
    19: "Travel & Events",
    20: "Gaming",
    21: "Videoblogging",
    22: "People & Blogs",
    23: "Comedy",
    24: "Entertainment",
    25: "News & Politics",
    26: "Howto & Style",
    27: "Education",
    28: "Science & Technology",
    29: "Nonprofits & Activism",
    30: "Movies",
    31: "Anime/Animation",
    32: "Action/Adventure",
    33: "Classics",
    34: "Comedy",
    35: "Documentary",
    36: "Drama",
    37: "Family",
    38: "Foreign",
    39: "Horror",
    40: "Sci-Fi/Fantasy",
    41: "Thriller",
    42: "Shorts",
    43: "Shows",
    44: "Trailers"
}

# Mapping der Kategorien
youtube_data['category_name'] = youtube_data['category'].map(category_mapping)
#%% md

youtube_data = youtube_data.drop(['category'], axis=1)
youtube_data.head()

video_counts = youtube_data['category_name'].value_counts()
print(video_counts)

plt.figure(figsize=(10, 6))

fig, ax = plt.subplots()

categories = video_counts.index
values = video_counts.values

bars = ax.bar(categories, values, color='grey')

for bar, category in zip(bars, categories):
    if category == 'Gaming':
        bar.set_color('green')

ax.set_title('Anzahl der Videos pro Kategorie')
ax.set_xlabel('Kategorie')
ax.set_ylabel('Anzahl der Videos')

plt.xticks(rotation=90)

plt.subplots_adjust(bottom=0.45)


plt.show()

gaming_data = youtube_data.loc[youtube_data['category_name'] == 'Gaming'].copy()
print(gaming_data.head())


sns.histplot(gaming_data['views_cleaned'], bins=15, color='blue', kde=True)
plt.title('Verteilung der Views für Gaming-Videos')
plt.xlabel('Views')
plt.ylabel('Anzahl der Videos')
plt.show()

sns.histplot(gaming_data['likes_cleaned'], bins=15, color='green', kde=True)
plt.title('Verteilung der Likes für Gaming-Videos')
plt.xlabel('Likes')
plt.ylabel('Anzahl der Videos')
plt.show()

channel_performance = gaming_data.groupby('channel').agg({'views_cleaned': 'mean', 'likes_cleaned': 'mean'})

top_channels = channel_performance.sort_values('views_cleaned', ascending=False).head(10)

fig, ax1 = plt.subplots()

sns.barplot(x=top_channels.index, y=top_channels['views_cleaned']/1e6, color='blue', ax=ax1)

ax2 = ax1.twinx()

sns.lineplot(x=top_channels.index, y=top_channels['likes_cleaned']/1e3, color='red', ax=ax2)

ax1.set_xticks(range(len(top_channels.index)))

ax1.set_xticklabels(top_channels.index, rotation=90)

ax1.set_title('Top 10 Kanäle nach durchschnittlichen Aufrufen und Likes')
ax1.set_xlabel('Kanal')
ax1.set_ylabel('Durchschnittliche Aufrufe (in Mio)')
ax2.set_ylabel('Durchschnittliche Likes (in Tsd)')

plt.show()

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
#erstellen von intervall bin
bins = list(range(0, 55, 5)) + [float('inf')]
#duration mithilfe von bins in intervall einteilen
youtube_data['duration_bins'] = pd.cut(youtube_data['duration'], bins = bins)
#average views für jeden intervall berechnen
average_views = youtube_data.groupby('duration_bins').agg({'views_cleaned': 'mean'})


# Erstellen des Plots
plt.figure(figsize=(10, 10))  # Größe des Plots festlegen


sns.barplot(x=average_views.index, y=average_views['views_cleaned']/1e6, color='blue')
plt.title('Durchschnittliche Aufrufe pro Videolänge')  # Titel des Plots
plt.xlabel('Videolänge (in Minuten)')  # Beschriftung der x-Achse
plt.ylabel('Durchschnittliche Aufrufe (in Mio)')  # Beschriftung der y-Achse
plt.xticks(rotation=90)  # Drehen der x-Achsen-Beschriftungen



# Anzeigen des Plots
plt.show()

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
#erstellen von intervall bin
bins = list(range(0, 55, 5)) + [float('inf')]
#duration mithilfe von bins in intervall einteilen
youtube_data['duration_bins'] = pd.cut(youtube_data['duration'], bins = bins)
#average likes für jeden intervall berechnen
average_likes = youtube_data.groupby('duration_bins').agg({'likes_cleaned': 'mean'})


# Erstellen des Plots
plt.figure(figsize=(10, 10))  # Größe des Plots festlegen


sns.barplot(x=average_likes.index, y=average_likes['likes_cleaned']/1e6, color='blue')
plt.title('Durchschnittliche Aufrufe pro Videolänge')  # Titel des Plots
plt.xlabel('Videolänge (in Minuten)')  # Beschriftung der x-Achse
plt.ylabel('Durchschnittliche likes (in Tsd)')  # Beschriftung der y-Achse
plt.xticks(rotation=90)  # Drehen der x-Achsen-Beschriftungen



# Anzeigen des Plots
plt.show()

# Sortieren der Daten nach 'hours_until_trend' in aufsteigender Reihenfolge
fastest_trending = gaming_data.sort_values('hours_until_trend')

# Auswahl der ersten fünf Zeilen
fastest_trending = fastest_trending.head(5)

# Anzeigen des DataFrames
print(fastest_trending)

import matplotlib.pyplot as plt
import seaborn as sns

# Extrahieren Sie den Wochentag aus dem Veröffentlichungsdatum
gaming_data['day_of_week'] = gaming_data['published_at'].dt.dayofweek

# Berechnen Sie die durchschnittliche Anzahl von Aufrufen und Likes für jeden Wochentag
average_views_likes = gaming_data.groupby('day_of_week').agg({'views_cleaned': 'mean', 'likes_cleaned': 'mean'})

# Stellen Sie die durchschnittliche Anzahl von Aufrufen für jeden Wochentag dar
plt.figure(figsize=(10, 5))
sns.barplot(x=average_views_likes.index, y=average_views_likes['views_cleaned'])
plt.title('Durchschnittliche Aufrufe nach Wochentag')
plt.xlabel('Wochentag')
plt.ylabel('Durchschnittliche Aufrufe')
plt.show()

# Stellen Sie die durchschnittliche Anzahl von Likes für jeden Wochentag dar
plt.figure(figsize=(10, 5))
sns.barplot(x=average_views_likes.index, y=average_views_likes['likes_cleaned'])
plt.title('Durchschnittliche Likes nach Wochentag')
plt.xlabel('Wochentag')
plt.ylabel('Durchschnittliche Likes')
plt.show()

import seaborn as sns
import matplotlib.pyplot as plt

# Gruppieren der Daten nach Kanal und Berechnen der durchschnittlichen Aufrufe und Likes
channel_performance = gaming_data.groupby('channel').agg({'views_cleaned': 'mean', 'likes_cleaned': 'mean'})

# Sortieren der Daten nach durchschnittlichen Aufrufen und Behalten der Top 10 Kanäle
top_channels = channel_performance.sort_values('views_cleaned', ascending=False).head(10)

# Erstellen eines Balkendiagramms für die durchschnittlichen Aufrufe
sns.barplot(x=top_channels.index, y=top_channels['views_cleaned'], color='blue')

# Erstellen eines Liniendiagramms für die durchschnittlichen Likes
sns.lineplot(x=top_channels.index, y=top_channels['likes_cleaned'], color='red', marker="o")

# Hinzufügen von Titeln und Beschriftungen
plt.title('Top 10 Kanäle nach durchschnittlichen Aufrufen und Likes')
plt.xlabel('Kanal')
plt.ylabel('Durchschnittliche Aufrufe und Likes')
plt.xticks(rotation=90)

# Anzeigen des Plots
plt.show()
print(youtube_data['hours_until_trend'])
