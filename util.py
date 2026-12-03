import scipy
import pandas as pd
import numpy as np


def samples_to_nm(dataset, samples):
    """
    Calculate the width in nanometers of some number of samples.
    :param dataset: spectral data used to identify frequency spacings
    :param samples: number of samples to calculate width of
    :return: spacing of N samples in nanometers
    """
    wavelength = dataset["wavelength"]
    dw = wavelength.iloc[1]-wavelength.iloc[0] # assuming even spacing
    return round(dw * samples * 10**3, 3)

def get_peak_info(df, feature_type = 'peak', verbose = False):
    """
    Use scipy to extract peaks from spectra.
    :param df: spectral data
    :param feature_type: "peak" or "valley", used to identify absorption and emmission features
    :param verbose: print peak constraints and statistics
    :return: dataframe of extracted peaks and properties (prominence, width, ..)
    """
    factor = 1 if feature_type == "peak" else -1

    threshold=[0.0,.1] # [min, max] height difference between peak and neighbors
    distance=30 # minimum distance (in samples) between adjacent extracted features
    prominence=0.1
    width=30 # minimum width (in samples) of extracted features
    rel_height=0.5 # the width evaluated at half height


    peak_indicies, peak_properties = scipy.signal.find_peaks(
        factor*df["reflectance"], height=None, threshold=threshold, distance=distance, prominence=prominence,
        width=width, wlen=None, rel_height=rel_height, plateau_size=None)

    if verbose:
        print(f"Found {len(peak_indicies)} {feature_type} features!")
        print("\tSearch parameters:")
        print(f"\tdifference between peak and neighbors = {threshold}",
          f"\n\tmin distance between features: {samples_to_nm(df, distance)} nm "
          f"\n\tmin prominence: {prominence}"
          f"\n\tmin width: {samples_to_nm(df, width)} nm \n")

    df[feature_type] = 0
    df.loc[peak_indicies, feature_type] = 1

    for key, arr in peak_properties.items():
        df.loc[peak_indicies, key] = arr

    return df[df[feature_type]==1]


def identify_known_features(spectral_features, feature_df):
    """
    identify known features, given a dataframe of extracted peaks and properties.
    :param spectral_features: known spectral features
    :param feature_df: extracted spectral features
    :return: dataframe of known features which align with extracted ones
    """
    feature_dict = []
    for feature in spectral_features:
        peak_idx = np.argmin(np.abs(feature_df["wavelength"] - feature))
        extracted_row = dict(feature_df.iloc[peak_idx])
        extracted_row['known_feature'] = feature
        feature_dict.append(extracted_row)

    return pd.DataFrame(feature_dict)



# calculating prominence manual style is for suckers

# def prominence(central_index, min_half_width = 40, max_half_width = 500):
#     """
#     :param max_half_width:
#     :param min_half_width:
#     :param central_index: peak idx to analyze
#     :return:
#     """
#     # if not min_half_width <= central_index < N-min_half_width:
#     #     return 0, 0
#
#     refs = dataset["reflectance"]
#     N = len(refs)
#
#     half_widths = range(min_half_width, max_half_width, 5)
#
#     peak_prominence = np.full(len(half_widths), np.nan)
#
#     for idx, half_width in enumerate(half_widths):
#
#         if central_index - half_width < 0 or central_index + half_width >= N:
#             continue
#
#         neighbors = np.concatenate([
#             refs[central_index-half_width:central_index],
#             refs[central_index+1:central_index+half_width+1]
#         ])
#
#         # print(refs[central_index], neighbors)
#         peak_prominence[idx] = refs[central_index] - np.mean(neighbors)
#
#     # print(peak_prominence)
#     if np.all(np.isnan(peak_prominence)):
#         print("All NaN at index:", central_index)
#         print("Reflectance:", refs[central_index])
#         return 0,0
#
#     best_width = np.nanargmax(np.abs(peak_prominence))
#     return peak_prominence[best_width], half_widths[best_width]
#
#
# # prominences, widths = [],[]
#
# # for i in range(N):
# #     peak_prominence, width = prominence(i)
# #     prominences.append(peak_prominence)
# #     widths.append(width)
# #
# #
# # dataset["prominence"] = prominences
# # dataset["width"] = widths
#
#
# # num_peaks = 50
# # dataset["prominence_ranking"] = np.argsort(dataset["prominence"], descending=True)
# #
# # prominent_peaks=dataset[dataset["prominence_ranking"] < num_peaks]
# # prominent_peaks.head(num_peaks)