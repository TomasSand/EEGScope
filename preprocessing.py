import mne


class Preprocessing():
    def __init__(self):
        self.low = 1
        self.high = 40
        self.raw = None

    def preprocessing(self, data):
        data = data * 1e-6
        ch_names = ['TP9', 'AF3', 'AF4', 'TP10']
        ch_types = ['eeg', 'eeg', 'eeg', 'eeg']
        sfreq = 256.0
        info = mne.create_info(ch_names=ch_names, sfreq=sfreq, ch_types=ch_types)
        self.raw = mne.io.RawArray(data, info)
        self.raw.set_montage('standard_1020')
        self.raw.filter(self.low, self.high, fir_design='firwin', verbose=False, filter_length='auto')
