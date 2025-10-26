import { Routes } from '@angular/router';
import { Home } from './pages/home/home';
import { UploadComponent } from './upload/upload';
import { Result } from './result/result';

export const routes: Routes = [
  { path: '', component: Home },
  { path: 'upload', component: UploadComponent },
  { path: 'result', component: Result }
];