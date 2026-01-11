#python
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from collections import Counter

# Dataset based on the unified analytical summary
data = {
    'Title': ['X-Men: Days of Future Past', 'Skyfall', 'World War Z'],
    'Year': [2014, 2012, 2013],
    'IMDb': [8.0, 7.8, 7.0],
    'RT': [90, 92, 66],
    'Budget_M': [200, 200, 190],
    'Box_Office_M': [747.9, 1110, 540.5],
    'Country': ['USA', 'UK', 'USA'],
    'Director': ['Bryan Singer', 'Sam Mendes', 'Marc Forster'],
    'Genres': [
        ['Action', 'Adventure', 'Sci-Fi', 'Thriller', 'Fantasy'],
        ['Action', 'Adventure', 'Thriller'],
        ['Action', 'Adventure', 'Horror', 'Sci-Fi', 'Thriller']
    ]
}

df = pd.DataFrame(data)

# Flatten genres for distribution
all_genres = [genre for genres in df['Genres'] for genre in genres]
genre_counts = Counter(all_genres)

# 1. Genre Distribution
plt.figure(figsize=(10, 6))
genres, counts = zip(*genre_counts.items())
plt.bar(genres, counts)
plt.title('Genre Distribution Across Movies')
plt.xlabel('Genres')
plt.ylabel('Frequency')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('genre_distribution.png')
plt.close()

# 2. Year Trends (IMDb and Box Office)
years = df['Year'].unique()
years.sort()
imdb_trend = [df[df['Year'] == year]['IMDb'].iloc[0] for year in years]
box_trend = [df[df['Year'] == year]['Box_Office_M'].iloc[0] for year in years]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

ax1.plot(years, imdb_trend, marker='o', color='b')
ax1.set_title('IMDb Score Trend by Year')
ax1.set_xlabel('Year')
ax1.set_ylabel('IMDb Score')
ax1.grid(True)

ax2.plot(years, box_trend, marker='o', color='g')
ax2.set_title('Box Office Trend by Year')
ax2.set_xlabel('Year')
ax2.set_ylabel('Box Office (Millions)')
ax2.grid(True)

plt.tight_layout()
plt.savefig('year_trends.png')
plt.close()

# 3. Rating Distribution (IMDb and RT)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# IMDb
ax1.hist(df['IMDb'], bins=3, edgecolor='black', alpha=0.7)
ax1.set_title('IMDb Rating Distribution')
ax1.set_xlabel('IMDb Score')
ax1.set_ylabel('Frequency')

# RT
ax2.hist(df['RT'], bins=3, edgecolor='black', alpha=0.7)
ax2.set_title('Rotten Tomatoes Score Distribution')
ax2.set_xlabel('RT Score')
ax2.set_ylabel('Frequency')

plt.tight_layout()
plt.savefig('rating_distribution.png')
plt.close()

print("Visualizations saved: genre_distribution.png, year_trends.png, rating_distribution.png")
