import React,{useEffect,useState} from 'react';
import {api,type Provider,type Duration,type Compatibility,type Booking} from '../../../packages/api-clients/src/api';
type Props={channel:'patient'|'associate';patientId:string};
export function BookingExperience({channel,patientId}:Props){
 const [providers,setProviders]=useState<Provider[]>([]),[providerId,setProviderId]=useState(''),[service,setService]=useState('routine-exam');
 const [compat,setCompat]=useState<Compatibility|null>(null),[duration,setDuration]=useState<Duration|null>(null),[slots,setSlots]=useState<string[]>([]),[slot,setSlot]=useState('');
 const [booking,setBooking]=useState<Booking|null>(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[requestKey,setRequestKey]=useState('');
 const provider=providers.find(p=>p.id===providerId);
 useEffect(()=>{api.providers().then(ps=>{setProviders(ps);if(ps.length)setProviderId(ps[0].id)}).catch(e=>setError(e.message))},[]);
 useEffect(()=>{setCompat(null);setDuration(null);setSlots([]);setSlot('');setBooking(null);setRequestKey('')},[providerId,service]);
 async function evaluate(){if(!provider)return;setBusy(true);setError('');try{
  const [c,d]=await Promise.all([api.compatibility(provider,service),api.duration(provider.practice_id,service)]);
  setCompat(c);setDuration(d);setSlots([]);setSlot('');
  if(c.outcome==='compatible'&&d.outcome==='determined'&&d.duration_minutes===30){const a=await api.availability(provider.id,provider.practice_id);setSlots(a.slots)}
 }catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 async function book(){if(!provider||!slot)return;setBusy(true);setError('');const key=requestKey||`padx-${crypto.randomUUID()}`;setRequestKey(key);
  try{const result=await api.book(patientId,provider.id,provider.practice_id,slot,key);setBooking(result)}catch(e){setError(`${(e as Error).message}. If the outcome is uncertain, verify the request before retrying.`)}finally{setBusy(false)}}
 async function recover(){if(!requestKey)return;setBusy(true);try{setBooking(await api.byRequest(requestKey));setError('')}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 return <section aria-label="Shared Booking Experience Product"><h2>Book an Appointment</h2><p className="notice">Shared booking product in the {channel} shell. Synthetic data and local-only consumer header. No real authentication.</p>
 <label htmlFor="provider">Provider</label><select id="provider" value={providerId} onChange={e=>setProviderId(e.target.value)}>{providers.map(p=><option key={p.id} value={p.id}>{p.display_name}</option>)}</select>
 <label htmlFor="service">Requested service</label><select id="service" value={service} onChange={e=>setService(e.target.value)}><option value="routine-exam">Routine exam</option><option value="specialty-exam">Specialty exam</option></select>
 <button disabled={busy||!provider} onClick={evaluate}>Evaluate Hypothetical Rules</button>
 {compat&&<p>Provider Compatibility — {compat.outcome}. {compat.explanation}</p>}
 {duration&&<p>Duration Decision — {duration.outcome}. {duration.duration_minutes??'Unknown'} minutes. {duration.explanation}</p>}
 {compat?.outcome==='insufficient_information'&&<p className="notice">Provider facts require freshness validation. This example does not automatically claim the data snapshot is current. An authorized domain validation or assisted path is required.</p>}
 {duration?.duration_minutes!==null&&duration?.duration_minutes!==undefined&&duration.duration_minutes!==30&&<p className="notice">Scheduling currently supports only synthetic 30-minute slots. A duration-aware Scheduling implementation is required before this service can be booked.</p>}
 {slots.length>0&&<><h3>Available Slots</h3><label htmlFor="slot">Select a slot</label><select id="slot" value={slot} onChange={e=>setSlot(e.target.value)}><option value="">Choose a slot</option>{slots.map(s=><option key={s} value={s}>{new Date(s).toLocaleString()}</option>)}</select><button disabled={!slot||busy||!!booking} onClick={book}>Confirm Booking</button></>}
 {booking&&<p className="notice" role="status">Confirmed. Booking ID {booking.id}</p>}
 {error&&<p className="error" role="alert">{error}</p>}
 {requestKey&&!booking&&<button disabled={busy} onClick={recover}>Check Booking Request Status</button>}
 <small>Scheduling remains authoritative for availability and booking. The decision rules are hypothetical and MIND is not deployed.</small></section>
}
