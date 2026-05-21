import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api';
import { AuthService } from '../../core/services/auth';

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './profile.html',
  styleUrl: './profile.scss'
})
export class ProfileComponent implements OnInit {
  profile: any   = null;
  favorites: any[] = [];
  loading  = true;
  editMode = false;
  avatarMode = false;
  saveMsg  = '';
  error    = '';

  form = { username: '', description: '', avatar: '' };

  avatarOptions = [
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=aqua',    label: 'Aqua'    },
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=music',   label: 'Music'   },
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=wave',    label: 'Wave'    },
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=beats',   label: 'Beats'   },
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=vinyl',   label: 'Vinyl'   },
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=melody',  label: 'Melody'  },
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=rhythm',  label: 'Rhythm'  },
    { url: 'https://api.dicebear.com/7.x/avataaars/svg?seed=treble',  label: 'Treble'  },
  ];

  constructor(
    private api: ApiService,
    private auth: AuthService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    if (!this.auth.isLoggedIn()) {
      this.router.navigate(['/login']); return;
    }
    this.loadProfile();
    this.loadFavorites();
  }

  loadProfile() {
    this.api.get('/auth/me').subscribe({
      next: (data: any) => {
        this.profile = data;
        this.form = {
          username:    data.username    || '',
          description: data.description || '',
          avatar:      data.avatar      || ''
        };
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => this.router.navigate(['/login'])
    });
  }

  loadFavorites() {
    this.api.get('/favorites/').subscribe({
      next: (data: any) => {
        this.favorites = data;
        this.cdr.detectChanges();
      }
    });
  }

  saveProfile() {
    this.error   = '';
    this.saveMsg = '';
    this.api.put('/auth/me/profile', this.form).subscribe({
      next: () => {
        this.saveMsg = 'Perfil actualizado correctamente';
        this.editMode = false;
        this.profile.username    = this.form.username;
        this.profile.description = this.form.description;
        this.profile.avatar      = this.form.avatar;
        localStorage.setItem('username', this.form.username);
        this.cdr.detectChanges();
        setTimeout(() => { this.saveMsg = ''; this.cdr.detectChanges(); }, 3000);
      },
      error: (err) => {
        this.error = err.error?.error || 'Error al guardar.';
        this.cdr.detectChanges();
      }
    });
  }

  selectAvatar(url: string) {
    this.form.avatar  = url;
    this.avatarMode   = false;
    this.cdr.detectChanges();
  }

  removeFavorite(songId: string) {
    this.api.delete(`/favorites/${songId}`).subscribe({
      next: () => {
        this.favorites = this.favorites.filter(f => f._id !== songId);
        this.profile.favorites_count = this.favorites.length;
        this.cdr.detectChanges();
      }
    });
  }

  getUsername()  { return this.auth.getUsername(); }
  logout()       { this.auth.logout(); }
  cancelEdit()   { this.editMode = false; this.avatarMode = false; }
  encodeURI(s: string) { return encodeURIComponent(s); }
}