# include <bits/stdc++.h>
using namespace std;

int main() {
    int res[10];
    for(int i=0;i<10;i++){
        int a =0;
        cin>>a;
        res[i] = a;
    }
    res.sort();
    for(int i=0;i<10;i++){
        cout<<res[i]<<" ";
    }
    return 0;
}