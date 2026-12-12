import {test,expect,routeBookingApi} from '../fixtures/isolated-booking';

test('shared booking journey confirms a synthetic routine appointment',async ({page,bookingApi},testInfo)=>{
 await routeBookingApi(page,bookingApi);
 await page.goto('/');
 await expect(page.getByRole('heading',{name:/PADX (Patient|Associate) Experience/})).toBeVisible();
 await expect(page.getByRole('heading',{name:'Book an Appointment'})).toBeVisible();
 await page.getByLabel('Provider').selectOption(testInfo.project.name === 'patient' ? 'provider-101' : 'provider-102');
 await page.getByLabel('Requested Service').selectOption('routine-exam');
 await page.getByRole('button',{name:'Validate and Evaluate Rules'}).click();
 await expect(page.getByText(/Authoritative Provider Validation.*verified/)).toBeVisible();
 await expect(page.getByText(/Provider Compatibility.*compatible/)).toBeVisible();
 await expect(page.getByText(/Appointment Duration.*30 minutes/)).toBeVisible();
 await expect(page.getByLabel('Choose an Appointment')).toBeVisible();
 const slot=page.getByLabel('Choose an Appointment');
 const choices=await slot.locator('option').count();
 expect(choices).toBeGreaterThan(1);
 await slot.selectOption({index:1});
 const bookingResponse=page.waitForResponse(response=>response.url().endsWith('/api/scheduling/v2/bookings')&&response.request().method()==='POST');
 await page.getByRole('button',{name:'Confirm Booking'}).click();
 const response=await bookingResponse;
 expect(response.status()).toBe(201);
 const created=await response.json();
 expect(created.patient_id).toBe(bookingApi.patientId);
 expect(created.request_key).toMatch(/^padx-[0-9a-f-]{36}$/);
 await expect(page.getByText(/Confirmed\. Booking ID/)).toBeVisible();
});

test('unsupported provider-service combination fails safely',async ({page})=>{
 await page.goto('/');
 await page.getByLabel('Provider').selectOption('provider-102');
 await page.getByLabel('Requested Service').selectOption('specialty-exam');
 await page.getByRole('button',{name:'Validate and Evaluate Rules'}).click();
 await expect(page.getByText(/Authoritative provider validation did not succeed/)).toBeVisible();
 await expect(page.getByRole('button',{name:'Confirm Booking'})).toHaveCount(0);
});
