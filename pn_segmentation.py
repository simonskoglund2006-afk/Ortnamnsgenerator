from pandas import read_csv
import pandas as pd

in_fp        =  r"Ortnamnsgenerator\CSV\raw_data.csv"
segmented_fp =  r"Ortnamnsgenerator\CSV\segmented_pn.csv"
unmatched_fp =  r"Ortnamnsgenerator\CSV\unmatched_pn.csv"
efterled_fp  =  r"Ortnamnsgenerator\TXT\efterled.txt"
andelser_fp  =  r"Ortnamnsgenerator\TXT\andelser.txt"
gen_led_fp   =  r"Ortnamnsgenerator\TXT\gen_led.txt"

df = read_csv(in_fp, sep=",")   # dataframe with columns: [id, name, place, lon, lat]

print("start")

out_cols = ["name", "efterled", "root", "andelse", "gen_led"] # "name", "root", "forled", "efterled", "andelse", "gen_led"

with open(efterled_fp, mode="r", encoding="utf-8-sig") as f:
    efterled_ls = list((el.split("/") for el in list(filter(None, f.read().splitlines()))))   # list of all efterled in format list(list(str)) #
with open(andelser_fp, mode="r", encoding="utf-8-sig") as f:
    andelser_ls = list((an.split("/") for an in list(filter(None, f.read().splitlines()))))    # list of all andelser in format list(list(str)) #
with open(gen_led_fp, mode="r", encoding="utf-8-sig") as f:
    gen_led_ls = list(filter(None, list(f.read().splitlines())))                                   # list of all generiskt led in format list(str) #

placenames = {a:[] for a in out_cols} # dict in format dict(str: list()) #

def make_dict(ls):
    dct = {}
    for a in sorted(ls):
        st = set(ai[0][0] for ai in a)
        for f in st:
            if f not in dct:
                dct[f] = []
            dct[f].append(a)
    return dct

andelser_dict = make_dict(andelser_ls)  # dict of all andelser in format dict(str: list(list(str))) #
efterled_dict = make_dict(efterled_ls)  # dict of all efterled in format dict(str: list(list(str))) #

names = df["name"].tolist()     # list of all full placenames in format list(str) #

for pn in names:
    pn_vars = {n: None for n in out_cols}
    sep_pn = pn.split(" ")
    stripped_pn = pn
    for i in range(1,4):
        if len(sep_pn) >= i:
            al, sp = " ".join(sep_pn[-i:]).lower(), " ".join(sep_pn[:-i]).lower()
            (gen_led, stripped_pn) = (al, sp) if al in gen_led_ls else (None, stripped_pn)

    for i in range(len(stripped_pn)-1, -1, -1):
        end = stripped_pn[i:]
        if end[0] in andelser_dict:
            for als in andelser_dict[end[0]]:
                if end in als or end in list(a+"s" for a in als) and end!=pn:
                    pn_vars["andelse"] = als[0]
        if end[0] in efterled_dict:
            for els in efterled_dict[end[0]]:
                if end.lower() in els or end.lower() in list(e+"s" for e in els) and end!=pn:
                    pn_vars["forled"] = stripped_pn[:i]
                    pn_vars["efterled"] = end[:-1] if end[-1] == "s" and end[:-1] in els else end
                    pn_vars["root"] = els[0]
        pn_vars["name"] = stripped_pn
        pn_vars["gen_led"] = gen_led
    for n in out_cols: placenames[n].append(pn_vars[n]) 

df_out = df[["id"]].join(pd.DataFrame(data=placenames,index=None)).join(df[["place","lat", "lon"]])

# print("df_out:")
# print(df_out.head())

unmatched = df_out[df_out["efterled"].isnull()][["id","name","andelse","gen_led","lat","lon"]]
segmented = df_out.dropna(subset = ["efterled"])

# print("\n\nunmatched:")
# print(unmatched.head())
# print("\n\nsegmented:")
# print(segmented.head())

unmatched.to_csv(unmatched_fp, index=False, sep=",")
segmented.to_csv(segmented_fp, index=False, sep=",")

print("done")