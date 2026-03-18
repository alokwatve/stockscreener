import argparse
import pandas as pd


SORT_ASC = True
SORT_DESC = False

SYMBOL = "Symbol"
EARNINGS_YIELD = "EarningsYield"
RETURN_ON_CAP = "ReturnOnCap"
RANK = "rank"
schwab = {
    EARNINGS_YIELD: ("Price/Earnings (TTM)", SORT_ASC),
    RETURN_ON_CAP: ("Return on Assets (MRFY)", SORT_DESC)
}
fidelity = {
    EARNINGS_YIELD: ("Earnings Yield (TTM)", SORT_DESC),
    RETURN_ON_CAP: ("Return on Assets (TTM)", SORT_DESC)
}
providers = (fidelity, schwab,)


def detect_provider(headers: list[str]):
    for i, provider in enumerate(providers):
        if all(column in headers for column, _ in provider.values()):
            #print(f"Your providers is {i}")
            return provider

def extract_sorted_ranked_df(dataframe: pd.DataFrame, column_tuple: tuple[str, bool]):
    column_name, sort_asc = column_tuple
    df = dataframe[[SYMBOL, column_name]].set_index(SYMBOL)
    df[column_name] = df[column_name].astype(str).str.strip("%$").astype(float)
    df = df.sort_values(column_name, ascending=sort_asc)
    df[RANK] = list(range(len(df)))
    #print(df)
    return df.drop(column_name, axis=1)


def process_file(filename: str):
    dataframe = pd.read_csv(filename)
    provider = detect_provider(dataframe.columns)

    df_ey = extract_sorted_ranked_df(dataframe, provider[EARNINGS_YIELD])
    df_roc = extract_sorted_ranked_df(dataframe, provider[RETURN_ON_CAP])
    combined_rank = df_ey.add(df_roc).sort_values(RANK)
    print(combined_rank.to_string())
    return combined_rank


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process a specified CSV file of stocks.")
    parser.add_argument("-f", "--filename", type=str, help="The path to the file for processing")
    parser.add_argument(
        "-f2", "--filename2", type=str,
        help="The path to the file for processing", required=False
    )
    args = parser.parse_args()
    df1 = process_file(args.filename)
    if args.filename2:
        df2 = process_file(args.filename2)
        print("Common\n" , set(df1.index).intersection(set(df2.index)))
