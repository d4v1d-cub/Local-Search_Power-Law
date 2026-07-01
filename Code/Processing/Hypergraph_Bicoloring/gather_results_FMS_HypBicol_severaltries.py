import os
import numpy as np
import fnmatch


def read_file(path, filein):
    try:
        fin = open(f'{path}/{filein}', "r")
    except (IOError, OSError):
        return []
    
    lines = fin.readlines()
    fin.close()
    
    return lines


def filter_files(path, K, seed0, ngr_batch, tl, ntries):
    files = []

    # Define the pattern for matching filenames
    pattern = f'FMS_HypBicol_K_{K}_N_*_eta_*_alpha_*_seed0_{seed0}_ngr_batch_{ngr_batch}_tl_{tl}_ntries_{ntries}.txt'

    # Iterate through the files in the specified directory
    for filename in os.listdir(path):
        if fnmatch.fnmatch(filename, pattern):
            # Extract the unique strings from the filename
            parts = filename.split('_') 
            files.append((filename, int(parts[5]), int(parts[7]), float(parts[9])))
    sorted_data = sorted(files, key=lambda x: (x[1], x[3], x[2]))  # Sort by mu value
    return sorted_data


def get_all_files(path, K, seed0_list, ngr_batch, tl, ntries):
    files = []
    for i in range(len(seed0_list)):
        seed0 = seed0_list[i]
        files_seed0 = filter_files(path, K, seed0, ngr_batch, tl, ntries)
        files.extend(files_seed0)
    return files


def group_files_by_params(files):
    grouped_files = {}
    for file_info in files:
        filename, N, eta, alpha = file_info
        key = (N, eta, alpha)
        if key not in grouped_files:
            grouped_files[key] = []
        grouped_files[key].append(filename)
    return grouped_files


def read_previous_data(file_prev_data):
    try:
        fin = open(file_prev_data, "r")
    except (IOError, OSError):
        return []
    
    print(f'Reading previous data from {file_prev_data}')
    lines = fin.readlines()
    fin.close()
    
    return lines


def gather_all(path_to_files, path_out, path_previous_data, K, seed0list, ngr_batch, tl, ntries):
    files = get_all_files(path_to_files, K, seed0list, ngr_batch, tl, ntries)
    grouped_files = group_files_by_params(files)
    for key, file_list in grouped_files.items():
        N, eta, alpha = key
        fout = open(f'{path_out}/FMS_HypBicol_K_{K}_N_{N}_eta_{eta}_alpha_{alpha:.3f}_tl_{tl}_ntries_{ntries}.txt', "w")
        file_prev_data = f'{path_previous_data}/FMS_HypBicol_K_{K}_N_{N}_eta_{eta}_alpha_{alpha:.3f}_tl_{tl}_ntries_{ntries}.txt'
        lines_prev = read_previous_data(file_prev_data)
        if len(lines_prev) > 0:
            for line in lines_prev:
                fout.write(line)
        ngraphs_prev = len(lines_prev)
        lines_to_print = []
        for filein in file_list:
            lines = read_file(path_to_files, filein)
            lines_to_print.extend(lines)
        ngraphs = len(lines_to_print) + ngraphs_prev
            
        for line in lines_to_print:
            fout.write(line)
        print(f'Wrote file for K={K}, N={N}, eta={eta}, alpha={alpha}, ngraphs={ngraphs}')
        fout.close()



K = 5
# path_to_files = '/media/david/Data/UH/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results/AllData'
# path_out = '/media/david/Data/UH/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results'
path_to_files = "/media/david/Seagate Expansion Drive/Salva/Salva_Data_Investigacion/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results/FMS/AllData/SeveralTries"
path_out = '/media/david/Seagate Expansion Drive/Salva/Salva_Data_Investigacion/Grupo_de_investigacion/LocalSearch/Hypergraph_Bicoloring/Results/FMS/AllData'
# path_to_files = "./"
# path_out = './ToDownload'
path_previous_data = '../Saved'

ngr_total = 500000
tl = 1000000
ngr_batch_other_list = [100, 20]
ntries = 100

for ngr_batch_other in ngr_batch_other_list:
    seed0list = [1]
    ngr_batch = ngr_batch_other

    while seed0list[-1] + ngr_batch_other < ngr_total:
        seed0list.append(seed0list[-1] + ngr_batch_other)

    gather_all(path_to_files, path_out, path_previous_data, K, seed0list, ngr_batch, tl, ntries)  