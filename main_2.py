import utils
import preprocessing


prep = preprocessing.Preprocessing()
bci_system = utils.BCI(prep)
print("Connecting to BCI device...")
bci_system.start_lsl()
bci_system.starting_acquisition()

