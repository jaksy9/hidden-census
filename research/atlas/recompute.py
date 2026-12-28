"""Work out the test errors again from atlas_test_regions.csv. Needs only pandas.
Error = share of the people who would have to move to another region of the country to match the hidden count."""
import pandas as pd, pathlib
T=pd.read_csv(pathlib.Path(__file__).with_name('atlas_test_regions.csv')); N=['our_rule','closest_count','HYDE']
E=pd.DataFrame({k:g for k,g in {n:(T[n+'_percent']-T.counted_percent).abs().groupby([T.country,T.hidden_count,T.version],sort=False).sum()/2 for n in N}.items()})
E=E.groupby(['country','hidden_count'],sort=False).mean(); print(E.round(1).to_string()); print('\nmean over the countries:',E.groupby('country').mean().mean().round(1).to_dict())
