__author__ = 'david'


def f_linear(n, val):
    return val


def f_quadratic(n, A):
    return A * n


def read_all(K, N_list, alpha_list, tl_list, eta):
    for j in range(len(N_list)):
        N = N_list[j]
        for tl in tl_list[j]:
            for alpha in alpha_list:
                fin_name = f'./Results/AllData/FMS_all_K_{K}_N_{N}_eta_{eta}_alpha_{alpha}_tl_{tl}.txt'
                try:
                    fin = open(fin_name, "r")
                    
                    for _ in range(8):
                        fin.readline()
                    
                    nit_list = []

                    while True:
                        j = fin.readline()
                        if not j:
                            break
                        line = j.split()
                        nit_list.append(float(line[1]))

                    fin.close()

                    nit_list.sort()
                    
                    foutname = f'./Results/AllData/FMS_ord_niter_K_{K}_N_{N}_eta_{eta}_alpha_{alpha}_tl_{tl}.txt'
                    fout = open(foutname, "w")
                    fout.write("# order  nit\n")
                    for i in range(len(nit_list)):
                        fout.write(str(i) + "\t" + str(nit_list[i]) + "\n")
                    fout.close()
                except(OSError, IOError):
                    print(fin_name + "  not read")
                    continue
    fout.close()


def build_tl_list(N_list, func_list):
    tl_list = []
    for i in range(len(N_list)):
        tl_list.append([])
        for j in range(len(func_list)):
            tl_list[i].append(func_list[j](N_list[i]))
    return tl_list


def main():
    exp_n_list = [10, 11, 12, 13, 14, 15, 16]
    K = 3
    eta="370"
    alpha_list = [418, 420]
    # K = 4
    # eta="293"
    # alpha_list = [955, 960, 964]
    func_list = [lambda n: f_linear(n, 50000), lambda n: f_quadratic(n, 16), lambda n: f_quadratic(n, 1000)]

    N_list = list(map(lambda x: 2 ** x, exp_n_list))

    tl_list = build_tl_list(N_list, func_list)

    read_all(K, N_list, alpha_list, tl_list, eta)

    return 0


if __name__ == '__main__':
    main()
