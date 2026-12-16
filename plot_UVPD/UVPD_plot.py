import numpy as np
import matplotlib.pyplot as plt
import csv
import latex
import scienceplots
import os

class UVPD_plotting:
    """ 
    Pretty plotting but without doing it in Origin. Can visualize UVPD photofragmentation efficiency data on its own, or with 
    predicted absorbance spectra and the associated roots contributing to the spectra overlaid on top. 
    """

    def __init__(self, roots: list[int], f_calcs: str, f_UVPD: str, compound: str):
        """..."""
        self.roots = roots
        self.f_calcs = f_calcs
        self.f_UVPD = f_UVPD
        self.compound = compound

    # All functions to extract data
    def extract_roots(self, f_calcs: str, roots: list[int]) -> list[np.array]:
        """
        Extracts calculated absorbance data for the roots contributing most significantly
        to the absorbance spectrum.
        ----
        Params:
        roots - list of the singificantly contributing roots
        f_calcs - name of csv file containing calculated data, including roots
        """
        roots_data = []
        with open(f_calcs, 'r') as f:
            reader = list(csv.DictReader(f))  # store all rows in memory
            for r in roots:
                PE_data = []
                for line in reader: #for key in d --> value = 
                    val = line[f'root{r}'].strip()  # remove whitespace
                    if val:  # only convert non-empty strings
                        PE_data.append(float(val))
                    else:
                        PE_data.append(0.0)
                roots_data.append(np.array(PE_data, dtype=float))
        return roots_data

    
    def extract_Calcs(self, f_calcs: str) -> np.array: ## HARDCODED TO TEST
        """
        Extracts calculated absorbance spectrum for the UV range using the specified method and level of theory.
        -----
        Params:
        f_calcs - name of csv file containing calculated data
        """
        calc_data = []
        with open(f_calcs, 'r') as f:
            f = csv.DictReader(f)
            for line in f:
                calc_data.append(float(line[f'Normalized Intensity prot_3bromoquinoline'])) # change according to molecule name (choose name notation & stick with it)
        return np.array(calc_data)


    def extract_UVPD(self, f_UVPD: str) -> tuple[np.array, np.array, np.array]: 
        """
        Extract normalized photofragmentation data obtained from the UVPD experiment.
        -----
        Params:
        f_UVPD - name of csv file containing experimental data
        """
        WL = []
        PE = []
        err = []
        with open(f_UVPD, 'r') as f:
            f = csv.DictReader(f)
            for line in f:
                WL.append(float(line['Wavelength']))
                PE.append(float(line['Normalized']))
                err.append(float(line['Std_err']))
            print(len(PE), len(err))
            print(PE)
        return np.array(WL), np.array(PE), np.array(err)
    
    def extract_UVPD_fragments(self, f_UVPD: str, frags: list[float]) -> list[np.array]:
        """
        Extract normalized photofragmentation data for individual fragments obtained from the UVPD experiment.
        """
        extracted_data = []

        for frag in frags:
            WL = []
            PE = []
            err = []
            with open(f_UVPD, 'r') as f:
                reader = csv.DictReader(f)
                for line in reader:
                    WL.append(float(line['Wavelength']))
                    PE.append(float(line[f'Normalized mz {frag}']))
                    err.append(float(line[f'Stdev mz {frag}']))
            extracted_data.append((np.array(WL), np.array(PE), np.array(err)))

        return extracted_data   

    def plot_UVPD(self, f_UVPD: str) -> None:
        """
        Plot normalized photofragmentation efficiency data obtained from UVPD experiment.
        -----
        Params:
        
        """
        pparam = dict(xlabel="Wavelength (nm)", ylabel="Calculated Absorbance/PE")
        WL, PE, err = self.extract_UVPD(f_UVPD) # extract experimental UVPD  data from file
        print('test')
        with plt.style.context(["science", "vibrant", "no-latex"]):
            fig, ax = plt.subplots(dpi = 300)
            ax.set_xlim(210, 400)
            ax.set_ylim(0, 1.3)
            ax.plot(WL, PE, label = 'UVPD', color = 'black', marker = 's', linestyle = '-', ms = 2)
            ax.fill_between(WL, PE - err, PE + err, color = 'dimgray', alpha = 0.2)
            ax.legend(title = 'DNPD, m/z 361', fontsize = 'small') # title="Order" (can add title to legend, not quite sure what)
            ax.autoscale(tight=True)
            ax.set(**pparam)
            # fig.savefig("figures/fig07.jpg", dpi=300) # change image filename
            plt.show()
            plt.close()
        print('done')

        # plot total UVPD and individual features for 2-3 fragments
    
    def plot_frags(self, f_UVPD:str, frags: list[float], compound: str) -> None:
        """..."""
        pparam = dict(xlabel="Wavelength (nm)", ylabel="Photofragmentation or calc. absorption (a.u.)")
        WL, PE, err = self.extract_UVPD(f_UVPD) # extract experimental UVPD  data from file
        
        frag_data = self.extract_UVPD_fragments(f_UVPD, frags)
        print(len(frag_data))
        colours = ['royalblue', 'firebrick', 'deepskyblue', 'purple']
        
        with plt.style.context(["science", "vibrant", "no-latex"]):
            fig, axs = plt.subplots(len(frags)+1, dpi = 300, sharex=True, sharey=True, figsize = (3.5, 3.5*len(frags)+1))
            
            axs[0].plot(WL, PE, label = 'Total PE', color = 'black', marker = 's', linestyle = '-', ms = 2)
            axs[0].fill_between(WL, PE - err, PE + err, color = 'dimgray', alpha = 0.2)
            axs[0].set_xlim(210, 400)
            axs[0].set_ylim(0, 1.3)
            axs[0].set_ylabel("Calculated Absorbance/PE")
            axs[0].legend(title = compound, fontsize = 8)
            
            for i in range(len(frags)):
                wl, pe, err_ = frag_data[i]
                axs[i+1].plot(wl, pe, label = f'm/z {frags[i]}', color = colours[i], marker = 's', linestyle = '-', ms = 2)
                axs[i+1].fill_between(wl, pe - err_, pe + err_, color = colours[i], alpha = 0.2)
                axs[i+1].set_xlim(210, 400)
                axs[i+1].set_ylim(0, 1.3)
                axs[i+1].set_ylabel("Calculated Absorbance/PE")
                axs[i+1].legend()
            axs[-1].set_xlabel("Wavelength (nm)")
            plt.subplots_adjust(hspace=0)
            # plt.tight_layout()
            plt.show()
            plt.close()
            
    def plot_ALL(self, fname_calc: str, fname_UVPD: str, roots: list[int], compound: str, ax) -> None:
        """
        Plot all normalized experimental and calculated data for UVPD experiment.
        -----
        Params:
        
        """
        pparam = dict(xlabel="Wavelength (nm)", ylabel="Photofragmentation or calc. absorption (a.u.)")
        WL_full = np.linspace(208, 400, num = 193) # double check this is right
        calc_PE = self.extract_Calcs(fname_calc)[58:]
        WL_UVPD, PE, err = self.extract_UVPD(fname_UVPD)
        roots_data = self.extract_roots(fname_calc, roots)

        with plt.style.context(["science", "vibrant", "no-latex"]):
            # fig, ax = plt.subplots(dpi = 300)
            ax.set_xlim(208, 400)
            ax.set_ylim(0, 1.3)
            ax.plot(WL_UVPD, PE, label = 'UVPD', color = 'dimgray')
            ax.fill_between(WL_UVPD, PE - err, PE + err, color = 'dimgray', alpha = 0.2)
            ax.plot(WL_full, calc_PE, label = 'VG | FC (all)', color = 'black', linestyle = 'dashdot')
            for i, root in enumerate(roots_data):
                ax.fill_between(WL_full,np.zeros(len(WL_full)), root[58:], label = f'$S_0$ to $S_{roots[i]}$', alpha = 0.3) # change 58 according to where UVPD data starts, also change colour
            ax.legend(loc = 'best', fontsize = 10) # title="Order" (can add title to legend, not quite sure what)
            ax.autoscale(tight=True)
            ax.set(**pparam)
            # fig.savefig("figures/fig07.jpg", dpi=300) # change image filename
            # plt.show()
            # plt.close()
