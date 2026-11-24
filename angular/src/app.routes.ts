import { Routes } from '@angular/router';
import { Landing } from './app/pages/landing/landing';

export const appRoutes: Routes = [
    { path: '', component: Landing },
    { path: '**', redirectTo: '' }
];
