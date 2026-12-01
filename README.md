# EEGScope

Real-time acquisition, processing and analysis of EEG data.

## Paper

Colafiglio, T., Lofù, D., Sorino, P., Lombardi, A., Narducci, F., Di Noia, T. **EEGScope: A Framework for the Real-Time Acquisition, Processing, and Analysis of EEG Data**. In: The 18th International Conference on Brain Informatics (BI 2025), pp. 188-204.

https://dl.acm.org/doi/10.1007/978-981-95-9575-4_15

## Files

- `muse_connection.py`: streams data from a Muse headset (muselsl)
- `main_2.py`: starts the acquisition from the LSL stream
- `preprocessing.py`: 1-40 Hz filtering (MNE)
- `utils.py`: band power metrics, sent via OSC to port 1337
- `eegscope.maxpat`: Max patch
