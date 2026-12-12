import {test,expect} from '@playwright/test';
const api='http://127.0.0.1:8000';

test('data product is read-only and requires the local consumer marker',async ({request})=>{
 const unauthorized=await request.get(`${api}/api/data-products/provider-practice/v1/providers`);
 expect(unauthorized.status()).toBe(403);
 const authorized=await request.get(`${api}/api/data-products/provider-practice/v1/metadata`,{headers:{'X-Reference-Consumer':'padx-local-reference'}});
 expect(authorized.ok()).toBeTruthy();
 expect((await authorized.json()).transaction_authority).toBe(false);
 const write=await request.post(`${api}/api/data-products/provider-practice/v1/providers`,{headers:{'X-Reference-Consumer':'padx-local-reference'},data:{}});
 expect(write.status()).toBe(405);
});

test('decision contract fails closed for stale facts',async ({request})=>{
 const result=await request.post(`${api}/api/decisions/v1/provider-compatibility`,{
  headers:{'X-Reference-Consumer':'padx-local-reference'},
  data:{service_code:'routine-exam',provider:{provider_id:'provider-101',practice_id:'practice-101',supported_services:['routine-exam'],provenance:'synthetic-fixture',freshness_confirmed:false}}
 });
 expect(result.ok()).toBeTruthy();
 expect((await result.json()).outcome).toBe('insufficient_information');
});
