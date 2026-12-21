#include "user_types.h"
#include <cstring>
void ecall_project_shadow(patient_record_t*,user_role_t,shadow_view_t*);
// Software-only approximation of one fixed-size input/output copy, NOT SGX.
void copy_project(patient_record_t* in,user_role_t role,shadow_view_t* out){
    patient_record_t local{}; shadow_view_t view{};
    std::memcpy(&local,in,sizeof(local));
    ecall_project_shadow(&local,role,&view);
    std::memcpy(out,&view,sizeof(view));
}
