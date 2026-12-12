import React, {useEffect,useState} from 'react';
import {api,type Provider,type Compatibility,type Duration,type Booking,type VerifiedFacts} from '../../../packages/api-clients/src/api';
type Props={channel:'patient'|'associate';patientId:string};
/**
 * Shared booking flow: verify facts and hypothetical rules before asking
 * authoritative Scheduling v2 to validate availability and commit a booking.
 */
export function BookingExperience({channel,patientId}:Props){
 const [providers,setProviders]=useState<Provider[]>([]);
 const [providerId,setProviderId]=useState('');
 const [service,setService]=useState('routine-exam');
 const [verified,setVerified]=useState<VerifiedFacts|null>(null);
 const [compat,setCompat]=useState<Compatibility|null>(null);
 const [duration,setDuration]=useState<Duration|null>(null);
 const [slots,setSlots]=useState<string[]>([]);
 const [slot,setSlot]=useState('');
 const [booking,setBooking]=useState<Booking|null>(null);
 const [requestKey,setRequestKey]=useState('');
 const [error,setError]=useState('');
 const [busy,setBusy]=useState(false);
 const provider=providers.find(p=>p.id===providerId);
 useEffect(()=>{let active=true;api.providers().then(ps=>{if(active){setProviders(ps);setProviderId(ps[0]?.id??'')}}).catch(e=>{if(active)setError((e as Error).message)});return()=>{active=false}},[]);
 useEffect(()=>{setVerified(null);setCompat(null);setDuration(null);setSlots([]);setSlot('');setBooking(null);setRequestKey('');setError('')},[providerId,service]);
 async function evaluate(){
  if(!provider)return;
  setBusy(true);setError('');setVerified(null);setCompat(null);setDuration(null);setSlots([]);setSlot('');setBooking(null);setRequestKey('');
  try{
   const facts=await api.validateProvider(provider.id,provider.practice_id,service);setVerified(facts);
   if(facts.outcome!=='verified'||!facts.facts_current){setError(`Authoritative provider validation did not succeed. ${facts.reason_code}`);return}
   const c=await api.compatibility(facts);setCompat(c);
   if(c.outcome!=='compatible'){setError(`Provider Compatibility did not permit progression. ${c.reason_code}`);return}
   const d=await api.duration(provider.practice_id,service);setDuration(d);
   if(d.outcome!=='determined'||!d.duration_minutes){setError(`Duration could not be determined. ${d.reason_code}`);return}
   const available=await api.availability(provider.id,provider.practice_id,d.duration_minutes);setSlots(available.slots);
  }catch(e){setError((e as Error).message)}finally{setBusy(false)}
 }
 async function book(){
  if(!provider||!slot||!duration?.duration_minutes)return;
  setBusy(true);setError('');
  const key=requestKey||`padx-${crypto.randomUUID()}`;setRequestKey(key);
  try{setBooking(await api.book(patientId,provider.id,provider.practice_id,slot,duration.duration_minutes,key))}
  catch(e){setError(`${(e as Error).message}. If the outcome is uncertain, check request status before retrying.`)}
  finally{setBusy(false)}
 }
 async function recover(){
  if(!requestKey)return;setBusy(true);
  try{setBooking(await api.byRequest(requestKey));setError('')}
  catch(e){setError((e as Error).message)}finally{setBusy(false)}
 }
 return <section aria-label="Shared Booking Experience Product">
  <h2>Book an Appointment</h2>
  <p className="notice">Shared Booking Experience Product in the {channel} shell. Synthetic local demonstration only. Identity and delegated authorization are not implemented.</p>
  <label htmlFor="provider">Provider</label>
  <select id="provider" value={providerId} onChange={e=>setProviderId(e.target.value)}>{providers.map(p=><option key={p.id} value={p.id}>{p.display_name}</option>)}</select>
  <label htmlFor="service">Requested Service</label>
  <select id="service" value={service} onChange={e=>setService(e.target.value)}><option value="routine-exam">Routine Exam</option><option value="specialty-exam">Specialty Exam</option></select>
  <button disabled={busy||!provider} onClick={evaluate}>Validate and Evaluate Rules</button>
  {verified&&<p>Authoritative Provider Validation — {verified.outcome}. {verified.reason_code}</p>}
  {compat&&<p>Provider Compatibility — {compat.outcome}. {compat.explanation}</p>}
  {duration&&<p>Appointment Duration — {duration.outcome}. {duration.duration_minutes??'Unknown'} minutes. {duration.explanation}</p>}
  {slots.length>0&&!booking&&<><h3>Available Slots</h3><label htmlFor="slot">Choose an Appointment</label><select id="slot" value={slot} onChange={e=>setSlot(e.target.value)}><option value="">Select a slot</option>{slots.map(s=><option key={s} value={s}>{new Date(s).toLocaleString()}</option>)}</select><button disabled={busy||!slot} onClick={book}>Confirm Booking</button></>}
  {booking&&<p className="notice" role="status">Confirmed. Booking ID {booking.id}. Start {new Date(booking.starts_at).toLocaleString()}. Duration {booking.duration_minutes} minutes.</p>}
  {error&&<p className="error" role="alert">{error}</p>}
  {requestKey&&!booking&&<button disabled={busy} onClick={recover}>Check Booking Request Status</button>}
  <small>Scheduling v2 owns availability, interval conflict validation and commit. Data products remain read-only. Rules and practice schedules are hypothetical.</small>
 </section>;
}
