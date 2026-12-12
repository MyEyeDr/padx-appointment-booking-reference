import React from 'react';
import {createRoot} from 'react-dom/client';
import {BookingExperience} from '../../../products/booking/src/BookingExperience';
import '../../../packages/design-system/src/styles.css';
createRoot(document.getElementById('root')!).render(<React.StrictMode><main><header><h1>PADX Patient Experience</h1><p>Local synthetic reference only</p></header><BookingExperience channel="patient" patientId="synthetic-patient-001"/></main></React.StrictMode>);
