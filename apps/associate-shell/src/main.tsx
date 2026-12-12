import React from 'react';
import {createRoot} from 'react-dom/client';
import {BookingExperience} from '../../../products/booking/src/BookingExperience';
import '../../../packages/design-system/src/styles.css';
createRoot(document.getElementById('root')!).render(<React.StrictMode><main><header><h1>PADX Associate Experience</h1><p>Simulated delegated context. Not production authorization.</p></header><BookingExperience channel="associate" patientId="synthetic-patient-002"/></main></React.StrictMode>);
