import requests
import pandas as pd
from bs4 import BeautifulSoup
import re
import seaborn as sns
import matplotlib.pyplot as plt

def pobierz_stronę(url):

    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Błąd pobierania danych ze strony: {e}")
        return None
    soup = BeautifulSoup(response.text, 'html.parser')
    main_table = soup.find('table', class_='wikitable sticky-header')
    if main_table:
        print("Pomyślnie znaleziono tabelę przy użyciu klas 'wikitable sticky-header'.")
        return main_table
    else:
        print("Nie udało się znaleźć tabeli z klasami 'wikitable sticky-header'.")
        return None

def porzadkowanie_danych(main_table):

    if main_table is None:
        return pd.DataFrame()

    data = []
    column_names = ['year', 'player', 'club']
    
    table_body = main_table.find('tbody')
    if not table_body:
        return pd.DataFrame()

    for row in table_body.find_all('tr'):
        cells_text = [cell.get_text(strip=True) for cell in row.find_all(['td', 'th'])]
        if len(cells_text) == 5 and cells_text[1] == '1st':
            year = cells_text[0]
            player = cells_text[2]
            club = cells_text[3]
            player = re.sub(r'\(\d+\)', '', player)
            player = re.sub(r'\[note\s\d+\]', '', player)

            data.append([year, player, club])
            
    df = pd.DataFrame(data, columns=column_names)
    return df

def czyszczenie(df):
    if df.empty:
        return df
    
    df['year'] = pd.to_numeric(df['year'], errors='coerce')
    df.dropna(subset=['year'], inplace=True)
    df['year'] = df['year'].astype('Int64')

    for col in ['player', 'club']:
        if col in df.columns:
            df[col] = df[col].replace({'': pd.NA, 'None': pd.NA})
            df[col] = df[col].astype(str).str.strip()
    
    return df

def analiza(df):
    """Wykonuje i drukuje podstawową analizę danych."""
    if df.empty:
        print("DataFrame jest pusty, analiza nie może zostać wykonana.")
        return

    print("\n--- Analiza Złotej Piłki (Zwycięzcy) ---")

    if 'player' in df.columns:
        most_wins_players = df['player'].value_counts()
        print("\n🏆 Zawodnicy z największą liczbą Złotych Piłek:")
        print(most_wins_players.head(10))

    if 'club' in df.columns:
        most_wins_clubs = df['club'].value_counts()
        print("\n⚽ Kluby z największą liczbą Złotych Piłek (w momencie wygranej):")
        print(most_wins_clubs.head(10))
        

def wizualizacja(df):
    """Tworzy i wyświetla wizualizacje danych o Złotej Piłce."""
    if df.empty:
        print("DataFrame jest pusty, nie można stworzyć wizualizacji.")
        return

    sns.set_theme(style="whitegrid")
    print("\n--- Tworzenie wizualizacji ---")

    # --- WIZUALIZACJA 1: Zawodnicy z największą liczbą Złotych Piłek ---

    # Przygotowanie danych: bierzemy top 10 zawodników
    top_players = df['player'].value_counts().nlargest(10)

    plt.figure(figsize=(12, 8))
    
    # Tworzenie wykresu
    barplot_players = sns.barplot(
        x=top_players.values, 
        y=top_players.index, 
        palette="flare"
    )
    
    # Dodawanie tytułu i etykiet
    plt.title("Top 10: Zawodnicy z największą liczbą Złotych Piłek", fontsize=16)
    plt.xlabel("Liczba zwycięstw", fontsize=12)
    plt.ylabel("Zawodnik", fontsize=12)
    
    # Wyświetlenie pierwszego wykresu
    print("Wyświetlam wykres nr 1: Top 10 zawodników...")
    plt.show()


    # --- WIZUALIZACJA 2: Kluby z największą liczbą Złotych Piłek ---

    # Przygotowanie danych: top 10 klubów
    top_clubs = df['club'].value_counts().nlargest(10)

    plt.figure(figsize=(12, 8))
    
    # Tworzenie wykresu
    sns.barplot(
        x=top_clubs.values, 
        y=top_clubs.index, 
        palette="viridis"
    )
    
    plt.title("Top 10: Kluby z największą liczbą Złotych Piłek", fontsize=16)
    plt.xlabel("Liczba zwycięstw", fontsize=12)
    plt.ylabel("Klub", fontsize=12)
    
    print("Wyświetlam wykres nr 2: Top 10 klubów...")
    plt.show()
           

def main():
    url = 'https://en.wikipedia.org/wiki/Ballon_d%27Or'
    main_table = pobierz_stronę(url)
    df_ballon_dor = porzadkowanie_danych(main_table)
    df_wyczyszczone = czyszczenie(df_ballon_dor)
    
    print("\n--- Próbka pobranych danych ---")
    print(df_wyczyszczone.head())
    print("\n--- Próbka ostatnich wyników ---")
    print(df_wyczyszczone.tail())
    
    analiza(df_wyczyszczone)
    df_wyczyszczone.to_csv('Zwycięzcy_Ballon_Dor.csv', sep= ';', index=False)
    wizualizacja(df_wyczyszczone)

main()