#include "user_types.h"
#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <cstring>
#include <algorithm>
#include <chrono>
#include <random>
#include <stdexcept>
#include <iomanip>
void ecall_project_shadow(patient_record_t*,user_role_t,shadow_view_t*);
void copy_project(patient_record_t*,user_role_t,shadow_view_t*);
using Fn=void(*)(patient_record_t*,user_role_t,shadow_view_t*);
static volatile uint64_t consume=0;
void must(bool b,const char* msg){if(!b)throw std::runtime_error(msg);}
template<size_t N>void put(char (&buf)[N],const std::string& s){must(s.size()<N,"field too long");std::memcpy(buf,s.c_str(),s.size()+1);}
std::vector<patient_record_t> read(const char* path){
 std::ifstream f(path); must(bool(f),"cannot open workload"); std::vector<patient_record_t> v; std::string l;
 while(std::getline(f,l)){std::istringstream s(l);std::string a[6];for(auto& t:a)must(bool(std::getline(s,t,'\t')),"bad row");patient_record_t r{};r.subject_id=std::stoull(a[0]);r.age=std::stoi(a[1]);put(r.name,a[2]);put(r.diagnosis,a[3]);put(r.social_security,a[4]);put(r.insurance,a[5]);v.push_back(r);}must(!v.empty(),"empty workload");return v;
}
void check(Fn fn,patient_record_t& r,user_role_t role){shadow_view_t o;std::memset(&o,0xA5,sizeof(o));fn(&r,role,&o);
 if(role==ROLE_ONCOLOGIST){std::string expected=std::string("NAME:")+r.name+" | DIAG:"+r.diagnosis+" | SSN:"+r.social_security+" | INS:"+r.insurance;
 must(o.subject_id==r.subject_id&&o.age==r.age&&o.is_sanitized==0&&std::string(o.visible_data)==expected.substr(0,255),"full projection mismatch");}
 else if(role==ROLE_RESEARCHER){std::string expected=std::string("NAME:***MASKED*** | DIAG:")+r.diagnosis+" | SSN:***MASKED***";
 must(o.subject_id==0&&o.age==r.age&&o.is_sanitized==1&&std::string(o.visible_data)==expected.substr(0,255),"research projection mismatch");
 must(std::string(o.visible_data).find(r.name)==std::string::npos&&std::string(o.visible_data).find(r.social_security)==std::string::npos,"sentinel disclosed");}
 else{must(o.subject_id==0&&o.age==0&&o.is_sanitized==0&&o.visible_data[0]=='\0',"unknown role returns data");}
}
double measure(Fn fn,std::vector<patient_record_t>& v,const std::vector<size_t>& seq){shadow_view_t o{}; uint64_t check=0;auto s=std::chrono::steady_clock::now();for(size_t i=0;i<seq.size();++i){fn(&v[seq[i]],(i%2)?ROLE_RESEARCHER:ROLE_ONCOLOGIST,&o);check+=o.subject_id+o.age+static_cast<unsigned char>(o.visible_data[0])+o.is_sanitized;}auto e=std::chrono::steady_clock::now();consume=check;return std::chrono::duration<double,std::micro>(e-s).count()/seq.size();}
int main(int argc,char**argv){try{must(argc==2,"usage: native_test workload.tsv");auto v=read(argv[1]);size_t n=0;for(auto& r:v){for(auto fn:{ecall_project_shadow,copy_project})for(auto role:{ROLE_ONCOLOGIST,ROLE_RESEARCHER,static_cast<user_role_t>(0)}){check(fn,r,role);n++;}}
 std::cerr<<"rows="<<v.size()<<" checks="<<n<<" all passed; sizeof(input)="<<sizeof(patient_record_t)<<" sizeof(output)="<<sizeof(shadow_view_t)<<"\n";
 std::vector<size_t> seq(200000);std::mt19937 gen(20261218);std::uniform_int_distribution<size_t> dist(0,v.size()-1);for(auto& x:seq)x=dist(gen);
 measure(ecall_project_shadow,v,seq);measure(copy_project,v,seq);
 std::cout<<"trial,direct_us,copy_wrapper_us\n"<<std::fixed<<std::setprecision(6);
 for(int i=1;i<=15;++i){double a,b;if(i%2){a=measure(ecall_project_shadow,v,seq);b=measure(copy_project,v,seq);}else{b=measure(copy_project,v,seq);a=measure(ecall_project_shadow,v,seq);}std::cout<<i<<','<<a<<','<<b<<'\n';}
 return 0;}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
