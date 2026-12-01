import pandas as pd
from pylsl import StreamInlet, resolve_stream
import numpy as np
import neurokit2 as nk
from pythonosc.udp_client import SimpleUDPClient

ip = "127.0.0.1"
port = 1337

client = SimpleUDPClient(ip, port)  # Create client


class BCI:
    def __init__(self, preprocessing):
        self.preprocessing = preprocessing
        self.inlet = None
        self.EEG = None
        self.band_buffer = None
        self.fs = 256
        self.focus = None
        self.band_channels_buffer = None

    def start_lsl(self):
        print("looking for an EEG stream...")
        streams = resolve_stream('type', 'EEG')

        # create a new inlet to read from the stream
        self.inlet = StreamInlet(streams[0])

        self.EEG = np.zeros((4, 0))
        self.band_buffer = []
        self.band_channels_buffer = []

    def starting_acquisition(self):
        self.inlet.flush()
        while True:
            if self.EEG.shape[1] < 1280:
                # # read buffer
                eeg = []
                eeg, timestamp = self.inlet.pull_chunk(max_samples=32)
                if eeg:
                    data = np.array(eeg)
                    data = data[:, 0:4]
                    data = data.T
                    self.EEG = np.hstack((self.EEG, data))
            else:
                self.preprocessing.preprocessing(self.EEG)

                # up_date_buffer
                by_channel = nk.eeg_power(self.preprocessing.raw, sampling_rate=self.fs,
                                          frequency_band=['Gamma', 'Beta', 'Alpha', 'Theta', 'Delta'])

                average = by_channel.mean(numeric_only=True, axis=0)

                self.band_buffer.append(
                    [average['Delta'], average['Theta'], average['Alpha'], average['Beta'], average['Gamma']])

                self.band_channels_buffer.append(by_channel)

                if len(self.band_buffer) == 50:
                    band_mean_ = np.array(self.band_channels_buffer)
                    band_mean_ = band_mean_.reshape(50, 24)
                    band_mean_ = pd.DataFrame(band_mean_)

                    AF3_beta = band_mean_[band_mean_[6] == 'AF3'][[8]]
                    AF3_alpha = band_mean_[band_mean_[6] == 'AF3'][[9]]
                    AF3_theta = band_mean_[band_mean_[6] == 'AF3'][[10]]
                    AF3_delta = band_mean_[band_mean_[6] == 'AF3'][[11]]

                    AF4_beta = band_mean_[band_mean_[12] == 'AF4'][[14]]
                    AF4_alpha = band_mean_[band_mean_[12] == 'AF4'][[15]]
                    AF4_theta = band_mean_[band_mean_[12] == 'AF4'][[16]]
                    AF4_delta = band_mean_[band_mean_[12] == 'AF4'][[17]]

                    focus = ((AF3_beta.mean().to_numpy()) / (AF3_delta.mean().to_numpy()))
                    relaxation = AF3_beta.mean().to_numpy() / AF3_delta.mean().to_numpy()
                    engagement = (AF3_beta.mean().to_numpy() /
                                  (AF3_alpha.mean().to_numpy() + AF3_theta.mean().to_numpy()))

                    # Valence Index
                    valence = ((AF4_alpha.mean().to_numpy() / AF4_beta.mean().to_numpy()) -
                               (AF3_alpha.mean().to_numpy() / AF3_beta.mean().to_numpy()))

                    print('relaxation :', relaxation)
                    print('focus :', focus)
                    print('engagement :', engagement)
                    print('Valence :', valence)
                    client.send_message("/metrics", [float(focus),
                                                     float(relaxation),
                                                     float(engagement),
                                                     float(valence)]
                                        )

                    # resize buffer
                    self.EEG = self.EEG[:, 32:]
                    # resize band_buffer
                    del self.band_buffer[0]
                    del self.band_channels_buffer[0]
                    print('')
                else:
                    # resize buffer
                    self.EEG = self.EEG[:, 32:]
