#include <iostream>
#include <fstream>
#include <map>
#include <stdlib.h>
#include <vector>
#include <gsl/gsl_randist.h>
#include <gsl/gsl_cdf.h>

using namespace std;

void init_ran(gsl_rng * &r, unsigned long s){
    const gsl_rng_type * T;
    gsl_rng_env_setup();
    T = gsl_rng_default;
    r = gsl_rng_alloc(T);
    gsl_rng_set(r, s);
}


typedef struct{
    vector <long> nodes_in;  // nodes inside the factor node
    vector <int> links;
}Thedge;


void init_graph(Thedge *&hedges, long M){
    if (M % 2 != 0){
        cout << "Error: the number of factor nodes must be even in the planted bicoloring model." << endl;
        exit(1);
    }else{
        hedges = new Thedge[M];

        for (long he = 0; he < M; he++){
            hedges[he].links = vector <int> ();
            hedges[he].nodes_in = vector <long> ();
        }
    }
}


void assign_vars(long N, vector <long> &ones, vector <long> &zeros, bool vals[], gsl_rng * r){
    ones = vector <long> ();
    zeros = vector <long> ();
    for (long i = 0; i < N; i++){
        if (gsl_rng_uniform_pos(r) < 0.5){
            ones.push_back(i);
            vals[i] = true;
        }else{
            zeros.push_back(i);
            vals[i] = false;
        }
    }
}


void add_variable_free(long N, long index, Thedge *hedges, gsl_rng * r, bool vals[], 
                       int *numfn, bool &val_prev, bool &cumul_equal){
    bool cond = false, val;
    long var;
    int h;
    while (!cond){
        var = gsl_rng_uniform_int(r, N);
        cond = true;
        h = 0;
        while (h < hedges[index].nodes_in.size() && cond){
            if (hedges[index].nodes_in[h] == var){
                cond = false;
            }
            h++;
        }
    }

    hedges[index].nodes_in.push_back(var);
    hedges[index + 1].nodes_in.push_back(var);
    hedges[index].links.push_back(1);
    hedges[index + 1].links.push_back(-1);
    numfn[var]++;
    val = vals[var];
    cumul_equal = cumul_equal && (val == val_prev);
    val_prev = val;
}


void add_variable_constrained(long N, long index, Thedge *hedges, gsl_rng * r, bool vals[], 
                              int *numfn, bool val_prev, vector <long> ones, 
                              vector <long> zeros){
    bool cond;
    long var;
    int h;
    if (val_prev){
        cond = false;
        while (!cond){
            var = zeros[gsl_rng_uniform_int(r, zeros.size())];
            cond = true;
            h = 0;
            while (h < hedges[index].nodes_in.size() && cond){
                if (hedges[index].nodes_in[h] == var){
                    cond = false;
                }
                h++;
            }
        }
        hedges[index].nodes_in.push_back(var);
        hedges[index + 1].nodes_in.push_back(var);
        hedges[index].links.push_back(1);
        hedges[index + 1].links.push_back(-1);
        numfn[var]++;
    }else{
        cond = false;
        while (!cond){
            var = ones[gsl_rng_uniform_int(r, ones.size())];
            cond = true;
            h = 0;
            while (h < hedges[index].nodes_in.size() && cond){
                if (hedges[index].nodes_in[h] == var){
                    cond = false;
                }
                h++;
            }
        }
        hedges[index].nodes_in.push_back(var);
        hedges[index + 1].nodes_in.push_back(var);
        hedges[index].links.push_back(1);
        hedges[index + 1].links.push_back(-1);
        numfn[var]++;
    }
}


long create_graph(long N, long M, int K, Thedge *&hedges, gsl_rng * r, long *&disc_before, 
                  bool disconnected[], vector <long> ones, vector <long> zeros, bool vals[]){
    disc_before = new long [N];
    int *numfn = (int *) calloc(N, sizeof(int));
    init_graph(hedges, M);
    int h;
    long var;
    bool cond, cumul_equal, val_prev, val;
    for (long index = 0; index < M; index+=2){
        var = gsl_rng_uniform_int(r, N);
        hedges[index].nodes_in.push_back(var);
        hedges[index + 1].nodes_in.push_back(var);
        hedges[index].links.push_back(1);
        hedges[index + 1].links.push_back(-1);
        numfn[var]++;
        cumul_equal = true;
        val_prev = vals[var];

        for (int w = 1; w < K - 1; w++){
            add_variable_free(N, index, hedges, r, vals, numfn, val_prev, cumul_equal);
        }
        
        if (cumul_equal){
            add_variable_constrained(N, index, hedges, r, vals, numfn, val_prev, ones, zeros);
        }else{
            add_variable_free(N, index, hedges, r, vals, numfn, val_prev, cumul_equal);
        }
    }

    long counter = 0;
    for (long i = 0; i < N; i++){
        disc_before[i] = counter;
        if (numfn[i] == 0){
            counter ++;
            disconnected[i] = true;
        }else{
            disconnected[i] = false;
        }
    }
    return counter;
}


void PrintCNFToInput(Thedge *hedges, long N, long M, long *disc_before, long ndisc){
    cout << "p" << "\t" << "cnf" << "\t" << N - ndisc << "\t" << M << endl;
    for (long he = 0; he < M; he++){
        for (int w = 0; w < hedges[he].nodes_in.size(); w++){
            cout << (hedges[he].nodes_in[w] - disc_before[hedges[he].nodes_in[w]] + 1) * 
                    hedges[he].links[w] << "\t";
        }
        cout << 0 << endl;
    }
}

void PrintPlantedSol(long N, bool disconnected[], bool vals[]){
    for (long i = 0; i < N; i++){
        if (!disconnected[i]){
            cout << vals[i] << "\t";
        }
    }
    cout << endl;
}



int main(int argc, char *argv[]) {
    long N = atol(argv[1]);
    long M = atol(argv[2]);
    M *= 2;
    int K = atoi(argv[3]);
    unsigned long seed = atol(argv[4]);

    Thedge *hedges;

    gsl_rng * r;
    init_ran(r, seed);

    long *disc_before;
    bool vals[N];
    bool disconnected[N];
    vector <long> ones, zeros;
    assign_vars(N, ones, zeros, vals, r);
    long ndisc = create_graph(N, M, K, hedges, r, disc_before, disconnected, ones, zeros, vals);

    PrintCNFToInput(hedges, N, M, disc_before, ndisc);
    PrintPlantedSol(N, disconnected, vals);

    return 0;
}