export type Provider={id:string;practice_id:string;display_name:string;supported_services:string[];qualifications:string[];as_of:string};
export type Compatibility={outcome:'compatible'|'incompatible'|'insufficient_information';reason_code:string;explanation:string};
export type Duration={outcome:'determined'|'insufficient_information';duration_minutes:number|null;slot_increment_minutes:number|null;explanation:string};
export type Booking={id:string;status:string;starts_at:string;request_key:string};
const localHeader={'X-Reference-Consumer':'padx-local-reference'};
async function request<T>(url:string,options:RequestInit={}):Promise<T>{const res=await fetch(url,options);if(!res.ok){const body=await res.json().catch(()=>({detail:res.statusText}));throw new Error(typeof body.detail==='string'?body.detail:`HTTP ${res.status}`);}return res.json() as Promise<T>;}
export const api={
 providers:()=>request<Provider[]>('/api/data-products/provider-practice/v1/providers',{headers:localHeader}),
 compatibility:(provider:Provider,service_code:string)=>request<Compatibility>('/api/decisions/v1/provider-compatibility',{method:'POST',headers:{...localHeader,'Content-Type':'application/json'},body:JSON.stringify({service_code,provider:{provider_id:provider.id,practice_id:provider.practice_id,supported_services:provider.supported_services,provenance:'synthetic-provider-practice-v1',freshness_confirmed:false}})}),
 duration:(practice_id:string,service_code:string)=>request<Duration>('/api/decisions/v1/appointment-duration',{method:'POST',headers:{...localHeader,'Content-Type':'application/json'},body:JSON.stringify({practice_id,service_code,configuration_current:true})}),
 availability:(provider_id:string,practice_id:string)=>request<{slots:string[]}>(`/api/scheduling/availability?provider_id=${encodeURIComponent(provider_id)}&practice_id=${encodeURIComponent(practice_id)}&days=7`),
 book:(patient_id:string,provider_id:string,practice_id:string,starts_at:string,key:string)=>request<Booking>('/api/scheduling/bookings',{method:'POST',headers:{'Content-Type':'application/json','Idempotency-Key':key},body:JSON.stringify({patient_id,provider_id,practice_id,starts_at})}),
 byRequest:(key:string)=>request<Booking>(`/api/scheduling/bookings/by-request/${encodeURIComponent(key)}`)
};
