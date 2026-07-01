__author__ = 'david'

import numpy as np


def f_linear(n, val):
    return val


def f_quadratic(n, A):
    return A * n


def read_all(N, K, alpha, tl, eta, nsampl_total):
    file_start = "out_FMS_K_" + str(K) + "_N_" + str(N) + "_eta_" + eta + "_alpha_" + str(alpha) + \
                 "_idumgraph_"
    file_end = "_tl_" + str(tl) + ".txt"

    counter = 0
    nit_list = []
    ef_list = []
    runtime_list = []
    seed_list = []
    for i in range(1, nsampl_total):
        file_in = file_start + str(i) + file_end
        try:
            fin = open(file_in, "r")
            cond = True
            for _ in range(15):
                j = fin.readline()
                if not j:
                    cond = False
                    # print("The file:" + file_in + "\nhas less than 15 lines...something went wrong")
                    break
            if cond:
                j = fin.readline()
                if not j:
                    # print("The file:" + file_in + "\nhas less than 16 lines...something went wrong")
                    continue
                else:
                    line = j.split()
                    ef_list.append(float(line[1]))
                    nit_list.append(float(line[5]) / N)
                    fin.readline()
                    line = fin.readline().split("=")
                    runtime_list.append(float(line[1]))
                    seed_list.append(i)
                    counter += 1
            fin.close()
        except(OSError, IOError):
            # print(file_in + "  not read")
            continue

    return counter, nit_list, ef_list, runtime_list, seed_list


def write_to_file(fout_name, K, N, tl, alpha, nsampl, nit_list, ef_list, runtime_list, seed_list, path_to_out):
    fo = open(path_to_out + "/" + fout_name, "w")
    fo.write("#FMS random " + str(K) + "-SAT\n")
    fo.write("#N=" + str(N) + "  nIter=" + str(tl) + "  alpha=" + str(alpha) + "   NSamples=" + str(nsampl) + "\n")
    av_nit = np.mean(nit_list)
    av_nit_sqr = np.dot(nit_list, nit_list) / nsampl
    av_ef = np.mean(ef_list)
    av_ef_sqr = np.dot(ef_list, ef_list) / nsampl
    av_rt = np.mean(runtime_list)
    av_rt_sqr = np.dot(runtime_list, runtime_list) / nsampl
    fo.write("#av(nit)\t" + str(av_nit) + "\n")
    fo.write("#std(nit)\t" + str(np.sqrt((av_nit_sqr - av_nit * av_nit) / nsampl)) + "\n")
    fo.write("#av(e)\t" + str(av_ef) + "\n")
    fo.write("#std(e)\t" + str(np.sqrt((av_ef_sqr - av_ef * av_ef) / nsampl)) + "\n")
    fo.write("#av(runtime)\t" + str(av_rt) + "\n")
    fo.write("#std(runtime)\t" + str(np.sqrt((av_rt_sqr - av_rt * av_rt) / nsampl)) + "\n")
    for i in range(nsampl):
        fo.write(str(ef_list[i]) + "\t" + str(nit_list[i]) + "\t" + str(runtime_list[i]) + "\t" + str(seed_list[i]) + "\n")
    fo.close()


def gather(K, N_list, tl_list, alpha_list, nsampl_total, path_prev_data, eta, path_to_out):
    for q in range(len(N_list)):
        N = N_list[q]
        for tl in tl_list[q]:
            for alpha in alpha_list:
                nsampl, nit_list, ef_list, runtime_list, seed_list = read_all(N, K, alpha, tl, eta, nsampl_total)
                
                if nsampl == 0:
                    print("No data for N=" + str(N) + "   alpha=" + str(alpha) + "   nIt=" + str(tl))
                else:
                    fout_name = "FMS_all_K_" + str(K) + "_N_" + str(N) + "_eta_" + eta + \
                                "_alpha_" + str(alpha) + "_tl_" + str(tl) + ".txt"
                    try:
                        fin = open(f'{path_prev_data}/{fout_name}', "r")
                        print(f'Found previous data for N={N}  alpha={alpha}  nIt={tl}')
                        for _ in range(8):
                            fin.readline()
                        counter = 0
                        while True:
                            j = fin.readline()
                            if not j:
                                break
                            line = j.split()
                            if int(line[3]) not in seed_list:
                                ef_list.append(float(line[0]))
                                nit_list.append(float(line[1]))
                                runtime_list.append(float(line[2]))
                                seed_list.append(int(line[3]))
                                counter += 1
                        nsampl += counter
                        fin.close()

                    except (IOError, OSError):
                        print(f'No previous data for N={N}  alpha={alpha}  nIt={tl}')
                    write_to_file(fout_name, K, N, tl, alpha, nsampl, nit_list, ef_list, runtime_list, seed_list, path_to_out)


def build_tl_list(N_list, func_list):
    tl_list = []
    for i in range(len(N_list)):
        tl_list.append([])
        for j in range(len(func_list)):
            tl_list[i].append(func_list[j](N_list[i]))
    return tl_list


def main():
    K = 4
    eta="293"
    ngraph_total = 7000
    exp_n_list = [10, 11, 12, 13, 14, 15, 16]
    alpha_list = [940, 948, 950, 955, 956, 958, 960, 962, 964, 966, 968, 970, 972, 974, 976, 980, 990]
    func_list = [lambda n: f_linear(n, 50000), lambda n: f_quadratic(n, 16)]

    path_to_prev = f'/home/2a/dm27124/KSAT/FMS/Saved/K_{K}'
    path_to_out = "/home/2a/dm27124/KSAT/FMS/Results"

    N_list = list(map(lambda x: 2 ** x, exp_n_list))

    tl_list = build_tl_list(N_list, func_list)

    gather(K, N_list, tl_list, alpha_list, ngraph_total, path_to_prev, eta, path_to_out)

    return 0


if __name__ == '__main__':
    main()
