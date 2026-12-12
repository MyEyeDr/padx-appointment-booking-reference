export type Provider = {id:string; practice_id:string; display_name:string; supported_services:string[]; qualifications:string[]; as_of:string};
export type VerifiedFacts = {provider_id:string;practice_id:string;service_code:string;outcome:'verified'|'incompatible'|'unavailable';reason_code:string;supported_services:string[];validated_at:string;provenance:string;facts_current:boolean};
export type Compatibility = {outcome:'compatible'|'incompatible'|'insufficient_information';reason_code:string;explanation:string;hypothetical:boolean};
export type Duration = {outcome:'determined'|'insufficient_information';duration_minutes:number|null;slot_increment_minutes:number|null;reason_code:string;explanation:string;hypothetical:boolean};
export type Booking = {id:string;patient_id:string;provider_id:string;practice_id:string;starts_at:string;ends_at:string;duration_minutes:number;request_key:string;status:string};
const localHeader = {'X-Reference-Consumer':'padx-local-reference'};
const journeyCorrelationId = `padx-${crypto.randomUUID()}`;
async function request<T>(url:string, options:RequestInit={}):Promise<T> {
 const headers = new Headers(options.headers);
 headers.set('X-Correlation-ID', journeyCorrelationId);
 const response=await fetch(url,{...options,headers});
 if (!response.ok) {
  const body=await response.json().catch(()=>({detail:response.statusText}));
  throw new Error(typeof body.detail==='string'?body.detail:`HTTP ${response.status}`);
 }
 return response.json() as Promise<T>;
}
const post=<T>(url:string,body:unknown,headers:Record<string,string>={})=>request<T>(url,{method:'POST',headers:{'Content-Type':'application/json',...headers},body:JSON.stringify(body)});
export const api = {
 providers:()=>request<Provider[]>('/api/data-products/provider-practice/v1/providers',{headers:localHeader}),
 validateProvider:(provider_id:string,practice_id:string,service_code:string)=>post<VerifiedFacts>('/api/provider-domain/v1/validate-provider',{provider_id,practice_id,service_code},localHeader),
 compatibility:(facts:VerifiedFacts)=>post<Compatibility>('/api/decisions/v1/provider-compatibility',{
   service_code:facts.service_code,
   provider:{provider_id:facts.provider_id,practice_id:facts.practice_id,supported_services:facts.supported_services,provenance:facts.provenance,freshness_confirmed:facts.outcome==='verified'&&facts.facts_current}
 },localHeader),
 duration:(practice_id:string,service_code:string)=>post<Duration>('/api/decisions/v1/appointment-duration',{practice_id,service_code,configuration_current:true},localHeader),
 availability:(provider_id:string,practice_id:string,duration_minutes:number)=>request<{slots:string[];duration_minutes:number}>(`/api/scheduling/v2/availability?provider_id=${encodeURIComponent(provider_id)}&practice_id=${encodeURIComponent(practice_id)}&duration_minutes=${duration_minutes}&days=7`),
 book:(patient_id:string,provider_id:string,practice_id:string,starts_at:string,duration_minutes:number,key:string)=>post<Booking>('/api/scheduling/v2/bookings',{patient_id,provider_id,practice_id,starts_at,duration_minutes},{'Idempotency-Key':key}),
 byRequest:(key:string)=>request<Booking>(`/api/scheduling/v2/bookings/by-request/${encodeURIComponent(key)}`)
};
