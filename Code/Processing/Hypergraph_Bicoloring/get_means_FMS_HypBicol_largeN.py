import os
import numpy as np
import fnmatch


def read_file(filein, N):
    try:
        fin = open(filein, "r")
    except (IOError, OSError):
        return (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0
    e_low_av = 0.0
    e_final_av = 0.0
    nit_av = 0.0
    log_nit_av = 0.0
    runtime_av = 0.0
    overlap_av = 0.0
    e_low_sqr_av = 0.0
    e_final_sqr_av = 0.0
    nit_sqr_av = 0.0
    log_nit_sqr_av = 0.0
    runtime_sqr_av = 0.0
    overlap_sqr_av = 0.0

    lines = fin.readlines()
    fin.close()
    
    for line in lines:
        line_split = line.split()
        e_low_av += float(line_split[0])
        e_final_av += float(line_split[1])
        nit_av += float(line_split[2]) / N
        log_nit_av += np.log(float(line_split[2]) / N)
        runtime_av += float(line_split[3])
        overlap_av += abs(float(line_split[4]))
        e_low_sqr_av += float(line_split[0]) ** 2
        e_final_sqr_av += float(line_split[1]) ** 2
        nit_sqr_av += (float(line_split[2]) / N) ** 2
        log_nit_sqr_av += np.log(float(line_split[2]) / N) ** 2
        runtime_sqr_av += float(line_split[3]) ** 2
        overlap_sqr_av += float(line_split[4]) ** 2

    if len(lines) == 0:
        return (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), 0
    e_low_av /= len(lines)
    e_final_av /= len(lines)
    nit_av /= len(lines)
    log_nit_av /= len(lines) 
    runtime_av /= len(lines)
    overlap_av /= len(lines)
    e_low_sqr_av /= len(lines)
    e_final_sqr_av /= len(lines)
    nit_sqr_av /= len(lines)
    log_nit_sqr_av /= len(lines)
    runtime_sqr_av /= len(lines)
    overlap_sqr_av /= len(lines)
    e_low_error = np.sqrt((e_low_sqr_av - e_low_av ** 2) / len(lines))
    e_final_error = np.sqrt((e_final_sqr_av - e_final_av ** 2) / len(lines))
    nit_error = np.sqrt((nit_sqr_av - nit_av ** 2) / len(lines))
    log_nit_error = np.sqrt((log_nit_sqr_av - log_nit_av ** 2) / len(lines))
    runtime_error = np.sqrt((runtime_sqr_av - runtime_av ** 2) / len(lines))
    overlap_error = np.sqrt((overlap_sqr_av - overlap_av ** 2) / len(lines))
    return (e_low_av, e_low_error), (e_final_av, e_final_error), (nit_av, nit_error), (log_nit_av, log_nit_error), (runtime_av, runtime_error), (overlap_av, overlap_error), len(lines)


def filter_files(path, K):
    files = []

    # Define the pattern for matching filenames
    pattern = f'FMS_nolimit_HypBicol_K_{K}_N_*_eta_*_alpha_*_ngraphs_*.txt'

    # Iterate through the files in the specified directory
    for filename in os.listdir(path):
        if fnmatch.fnmatch(filename, pattern):
            # Extract the unique strings from the filename
            parts = filename.split('_') 
            files.append((filename, int(parts[6]), int(parts[8]), int(float(parts[10]) * 1000)))
    sorted_data = sorted(files, key=lambda x: (x[1], x[3], x[2]))  # Sort by mu value
    return sorted_data


def parse_all(path_to_files, path_out, fileout, K, ndigits=6):
    fout = open(f'{path_out}/{fileout}', "w")
    fout.write("# N   eta   alpha   e_low_av   e_low_error   e_final_av   e_final_error   nit_av   nit_error   log_nit_av   log_nit_error   runtime_av   runtime_error   overlap_av   overlap_error   nsamples\n")
    files = filter_files(path_to_files, K)
    data_to_print = {}
    for filename, N, eta, alpha in files:
        filein = f'{path_to_files}/{filename}'
        (e_low_av, e_low_error), (e_final_av, e_final_error), (nit_av, nit_error), (log_nit_av, log_nit_error), (runtime_av, runtime_error), (overlap_av, overlap_error), nsamples = read_file(filein, N)
        if nsamples > 0:
            if f'{N}, {eta}, {alpha}' not in data_to_print:
                data_to_print[f'{N}, {eta}, {alpha}'] = ((e_low_av, e_low_error), (e_final_av, e_final_error), (nit_av, nit_error), (log_nit_av, log_nit_error), (runtime_av, runtime_error), (overlap_av, overlap_error), nsamples)
            else:
                if nsamples > data_to_print[f'{N}, {eta}, {alpha}'][-1]:
                    data_to_print[f'{N}, {eta}, {alpha}'] = ((e_low_av, e_low_error), (e_final_av, e_final_error), (nit_av, nit_error), (log_nit_av, log_nit_error), (runtime_av, runtime_error), (overlap_av, overlap_error), nsamples)
            print(f'Processed   N={N} eta={eta} alpha={alpha} nsamples={nsamples}')
    for key in data_to_print:
        N, eta, alpha = map(int, key.split(', '))
        (e_low_av, e_low_error), (e_final_av, e_final_error), (nit_av, nit_error), (log_nit_av, log_nit_error), (runtime_av, runtime_error), (overlap_av, overlap_error), nsamples = data_to_print[key]    
        fout.write(f"{N} {eta} {alpha} {e_low_av:.{ndigits}f} {e_low_error:.{ndigits}f} {e_final_av:.{ndigits}f} {e_final_error:.{ndigits}f} {nit_av:.{ndigits}f} {nit_error:.{ndigits}f} {log_nit_av:.{ndigits}f} {log_nit_error:.{ndigits}f} {runtime_av:.{ndigits}f} {runtime_error:.{ndigits}f} {overlap_av:.{ndigits}f} {overlap_error:.{ndigits}f} {nsamples}\n")
        print(f'Printed   N={N} eta={eta} alpha={alpha} nsamples={nsamples}')
        fout.flush()
    fout.close()



K = 5
# path_to_files = '/media/david/Data/UH/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results/AllData'
# path_out = '/media/david/Data/UH/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results'
path_to_files = "/media/david/Seagate Expansion Drive/Salva/Salva_Data_Investigacion/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results/AllData"
path_out = '/media/david/Seagate Expansion Drive/Salva/Salva_Data_Investigacion/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results'
fileout = f'FMS_HypBicol_nolimit_K_{K}_largeN.txt'
parse_all(path_to_files, path_out, fileout, K)