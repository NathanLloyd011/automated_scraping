import numpy as np
import pandas as pd
import csv
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent.parent
PATH = "KM-03_Automated_Webscraping_as_a_Data_Source\\KM-03 Automated Webscraping as a Data Source - Copy\\KM-03 Practical Resources"

dataframe: pd.DataFrame = pd.read_csv(BASE_PATH / PATH / "enquiries_raw.csv")
dataframe = dataframe.drop_duplicates()

phone_dataframe = pd.read_csv("phones.csv")
# print(phone_dataframe)

def clean_dates(df: pd.DataFrame):
    df['received'] = pd.to_datetime(df['received'], format='mixed')
    df['received'] = df['received'].dt.strftime("%Y-%m-%d")


def convert_budgets(df: pd.DataFrame):
    df['budget'] = df['budget'].replace(["R", "k", " "], "", regex=True)
    df['budget'] = df['budget'].str.replace(r"[.,]\d{2}(?!\d)", "", regex=True)
    df['budget'] = df['budget'].str.replace(r"[.,](\d{1})(?!\d)", r"\g<1>00", regex=True)
    df['budget'] = df['budget'].replace(r"^(\d{2})$", r"\g<1>000", regex=True)
    df['budget'] = df['budget'].replace(",", "", regex=True)


def standardise_city(df: pd.DataFrame):
    df['city'] = df['city'].str.capitalize()

    df['city'] = df['city'].replace(["Dbn", "Ethekwini"], "Durban", regex=True).str.strip()
    df['city'] = df['city'].replace(["Pta", "Tshwane"], "Pretoria", regex=True).str.strip()
    df['city'] = df['city'].replace(["Jhb", "Joburg"], "Johannesburg", regex=True).str.strip()
    df['city'] = df['city'].replace(["Cpt", "Cape town", "Kaapstad"], "Cape Town", regex=True).str.strip()


def format_phone(df: pd.DataFrame):
    df['phone'] = df['phone'].astype(str).replace(r'\D', '', regex=True)
    df['phone'] = df['phone'].astype(str).replace(r'^0(\d{9})$', r'+27\1', regex=True)
    df['phone'] = df['phone'].astype(str).replace(r'^27(\d{9})$', r'+27\1', regex=True)


def get_market_consent(df: pd.DataFrame):
    # Mark all blank consent as False
    # No explicit consent was given, so it should be treated/marked as such
    df['marketing_consent'] = df['marketing_consent'].fillna("False")
    df['marketing_consent'] = df['marketing_consent'].replace(to_replace=["Y", "yes", "YES"], value="True")
    df['marketing_consent'] = df['marketing_consent'].replace(to_replace=["n", "No"], value="False")


def standardise_listing_ids(df: pd.DataFrame):
    df['listing_id'] = df['listing_id'].str.replace(r"([a-zA-Z]+)(\d+)", r"\1-\2", regex=True).str.upper()


def join_dataframes(df1: pd.DataFrame, df2: pd.DataFrame) -> pd.DataFrame:
    return pd.merge(
        df1,
        df2[["listing_id", "brand", "model", "status"]],
        on="listing_id",
        how="left"
    )


clean_dates(dataframe)
get_market_consent(dataframe)
convert_budgets(dataframe)
standardise_city(dataframe)
standardise_listing_ids(dataframe)
format_phone(dataframe)
clean_enquires = join_dataframes(dataframe, phone_dataframe)
clean_enquires.to_csv("enquiries_clean.csv", index=False)
