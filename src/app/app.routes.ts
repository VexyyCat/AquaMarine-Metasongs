import { Routes } from '@angular/router';
import { HomeComponent } from './pages/home/home';
import { SearchComponent } from './pages/search/search';
import { UploadComponent } from './pages/upload/upload';
import { LoginComponent } from './pages/login/login';
import { RegisterComponent } from './pages/register/register';
import { ProfileComponent } from './pages/profile/profile';
import { SongDetailComponent } from './pages/song-detail/song-detail';

export const routes: Routes = [
  { path: '',         component: HomeComponent },
  { path: 'search',   component: SearchComponent },
  { path: 'upload',   component: UploadComponent },
  { path: 'login',    component: LoginComponent },
  { path: 'register', component: RegisterComponent },
  { path: 'profile',  component: ProfileComponent },
  { path: 'song/:id', component: SongDetailComponent },
  { path: '**',       redirectTo: '' }
];