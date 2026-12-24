// R20 draft router. Standard input describes pad boxes, obstacles, and net widths.
// Units mm. A* on 0.05 mm centres. Through vias, 45 degree steps, via in pad as a fallback.
// The KiCad DRC remains authoritative. This search does not solve SI or match pairs.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <queue>
#include <tuple>
#include <map>
#include <set>
#include <vector>
#include <string>
using namespace std;
constexpr double pitch=.05, via=.30, gap=.10;
const double widths[]={.10,.16,.25,.40};
int W,H,L,P;
struct Point{int x,y,l; int id()const{return l*P+y*W+x;}};
Point point(int i){return {i%W,i%P/W,i/P};}
using Marks=vector<short>;
vector<char> inpad;
Marks avoid[4], hole;
vector<int> prevp,cost,seen;
map<int,vector<int>> pads,tree;
map<int,int> order,level,preferred;
map<int,int> existing;
set<int> small;
set<int> plane;
int seq;
void mark(short &v,int n){if(!v)v=n; else if(v!=n)v=-1;}
void obstacle(int layer,double x,double y,double w,double h,int n,bool pad,bool drill){
    double r=pad?0:w*.5,a=pad?w*.5:0,b=pad?h*.5:0;
    int x0=max(0,(int)floor((x-a-r-.6)/pitch)),y0=max(0,(int)floor((y-b-r-.6)/pitch));
    for(int j=y0;j<H && j*pitch<y+b+r+.6;j++) for(int i=x0;i<W && i*pitch<x+a+r+.6;i++){
        double dx=max(0.,abs(i*pitch-x)-a),dy=max(0.,abs(j*pitch-y)-b);
        double d=sqrt(dx*dx+dy*dy)-r;
        int p=j*W+i;
        if(d<via/2+gap+.002)mark(hole[p],n);
        if(pad && d<via/2+.075)inpad[p]=1;
        if(drill && d<via/2+.049)hole[p]=-1;
        for(int t=0;t<4;t++)if(d<widths[t]/2+gap+.002)mark(avoid[t][p+layer*P],n);
    }
}
int oct(int a,int b){
    int dx=abs(a%W-b%W),dy=abs((a%P)/W-(b%P)/W);
    return max(dx,dy)*10+min(dx,dy)*4+(a/P!=b/P?450:0);
}
bool allowed(int n,int p,int t){auto u=avoid[t][p];return u==0||u==n;}
bool canvia(int p,int n){return !hole[p%P]||hole[p%P]==n;}
struct Node{int f,g,id;bool operator<(const Node&o)const{return tie(f,g,id)>tie(o.f,o.g,o.id);}};
vector<int> path(int n,int start,int goal,int t,bool power,bool vip=false){
    if(power&&!allowed(n,start,t))return {};
    priority_queue<Node> q;
    seq++;
    auto add=[&](int p,int c,int before){
        if(seen[p]==seq && cost[p]<=c)return;
        prevp[p]=before;seen[p]=seq;cost[p]=c;
        int h=power?0:oct(p,goal);
        q.push({c+h+h/5,c,p});
    };
    if(power)add(start,0,-1);
    else {
        if(!allowed(n,goal,t))return {};
        for(int p:tree[n])if(allowed(n,p,t))add(p,0,-1);
    }
    int count=0;
    int dirs[]={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
    while(!q.empty()){
        auto v=q.top();q.pop();
        int p=v.id;
        if(v.g!=cost[p])continue;
        if(++count>850000)return {};
        if((!power&&p==goal)||(power&&canvia(p,n)&&(vip||!inpad[p%P]))){
            vector<int> b;
            for(int k=p;k!=-1;k=prevp[k])b.push_back(k);
            reverse(b.begin(),b.end()); return b;
        }
        if(power&&v.g>1900)break;
        for(int j=0;j<8;j++){
            int k=p+dirs[j];if(!allowed(n,k,t))continue;
            if(j>=4&&(!allowed(n,p+((dirs[j]>0)?W:-W),t)||!allowed(n,p+((dirs[j]==W+1||dirs[j]==-W+1)?1:-1),t))) continue;
            int turn=prevp[p]>=0&&p-prevp[p]!=dirs[j]?24:0;
            add(k,v.g+(j<4?10:14)+turn,p);
        }
        if(!power&&(canvia(p,n)|| (existing.count(p%P)&&existing.at(p%P)==n))&&(vip||!inpad[p%P])&&(prevp[p]<0||prevp[p]/P==p/P)){
            for(int z=0;z<L;z++)if(z!=p/P){
                int k=p%P+z*P;
                if(allowed(n,k,t))add(k,v.g+540+(inpad[p%P]?120:0)+8*abs(z-p/P),p);
            }
        }
    }
    return {};
}
set<int> holes;
void placevia(int n,int p){
    Point u=point(p);
    if(!holes.insert(p%P).second)return;
    existing[p%P]=n;
    for(int z=0;z<L;z++){
        obstacle(z,u.x*pitch,u.y*pitch,via,0,n,false,true);
        tree[n].push_back(z*P+p%P);
    }
    cout<<"V "<<n<<" "<<u.x*pitch<<" "<<u.y*pitch<<"\n";
}
void commit(int n,const vector<int>& route,int t){
    int last=route.front();
    for(size_t i=0;i<route.size();i++){
        int p=route[i]; Point u=point(p);tree[n].push_back(p);
        obstacle(u.l,u.x*pitch,u.y*pitch,widths[t],0,n,false,false);
        bool jump=i+1<route.size()&&route[i+1]/P!=p/P;
        if(i+1==route.size()||jump||(i>0&&p-route[i-1]!=route[i+1]-p)){
            if(last!=p){
                auto a=point(last);
                cout<<"T "<<n<<" "<<u.l<<" "<<widths[t]<<" "<<a.x*pitch<<" "<<a.y*pitch<<" "<<u.x*pitch<<" "<<u.y*pitch<<"\n";
            }
            last=p;
        }
        if(jump){placevia(n,p);last=route[i+1];}
    }
}
int main(){
    double width,height; int circle;
    if(!(cin>>width>>height>>circle>>L))return 1;
    W=lround(width/pitch)+1;H=lround(height/pitch)+1;P=W*H;
    hole.resize(P);inpad.resize(P); for(auto &a:avoid)a.resize(P*L);
    prevp.resize(P*L);seen.resize(P*L);cost.resize(P*L);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        double a=x*pitch,b=y*pitch;
        double d=circle?width/2-hypot(a-width/2,b-height/2):min({a,b,width-a,height-b});
        if(d<via/2+.275)hole[y*W+x]=-1;
        for(int t=0;t<4;t++)if(d<widths[t]*.5+.255)
            for(int l=0;l<L;l++)avoid[t][l*P+y*W+x]=-1;
    }
    int n,l,t,ord,pl,pref;double x,y,w,h;
    while(cin>>n>>l>>x>>y>>w>>h>>t>>ord>>pl>>pref){
        obstacle(l,x,y,w,h,n,true,false);
        if(n<=0) continue;
        auto p=Point{(int)lround(x/pitch),(int)lround(y/pitch),l}.id();
        preferred[n]=pref;
        if(L>4 && (min(w,h)<.48||pref))small.insert(p);
        pads[n].push_back(p);level[n]=t;order[n]=ord;
        if(pl)plane.insert(n);
    }
    vector<int> nets; for(auto &a:pads)nets.push_back(a.first);
    sort(nets.begin(),nets.end(),[](int a,int b){return tie(order[a],a)<tie(order[b],b);});
    // Escape fine pitch arrays before laying long routes. Seed each
    // via as a separate terminal until its net is actually connected.
    for(int n:nets){
        if(pads[n].size()<2)continue;
        for(int &p:pads[n])if(small.count(p)){
            auto v=path(n,p,0,0,true,true);
            if(v.empty()||v.size()>37)continue;
            commit(n,v,0);placevia(n,v.back());
            p=v.back()%P+(preferred[n]?preferred[n]:1+n%(L-2))*P;
            tree[n].clear();
        }
    }
    for(int pass=0;pass<2;pass++)for(int net:nets){
        auto &all=pads[net];
        if(plane.count(net)){
            if(pass)continue;
            for(int p:all){
                if(existing.count(p%P)&&existing.at(p%P)==net)continue;
                vector<int> v;int j=level[net];
                for(;j>=0;j--){
                    v=path(net,p,0,j,true,true);
                    if(!v.empty()&&(v.size()<37||!j))break;
                }

                if(v.empty()){cout<<"X "<<net<<" "<<p<<"\n";continue;}
                commit(net,v,j);placevia(net,v.back());
            }
            continue;
        }
        if(all.size()<2)continue;
        vector<int> todo;
        if(!pass){
            int first=0,md=10000000;
            for(int i=0;i<(int)all.size();i++)for(int j=0;j<i;j++)
                if(oct(all[i],all[j])<md){first=j;md=oct(all[i],all[j]);}
            tree[net].push_back(all[first]);all.erase(all.begin()+first);
        }
        while(!all.empty()){
            int k=0,best=10000000;
            for(int i=0;i<(int)all.size();i++)for(int p:tree[net])
                if(oct(p,all[i])<best){best=oct(p,all[i]);k=i;}
            int goal=all[k];all.erase(all.begin()+k);
            vector<int> v;int j=level[net];
            for(;j>=0;j--){
                v=path(net,0,goal,j,false,true);
                if(!v.empty())break;
            }

            if(v.empty()){todo.push_back(goal);continue;}
            commit(net,v,j);
        }
        all=todo;
        if(pass||todo.size()==1)for(int p:todo)cout<<"X "<<net<<" "<<p<<"\n";
    }
}
