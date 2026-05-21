import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../core/services/auth';
import { ApiService } from '../../core/services/api';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  templateUrl: './navbar.html',
  styleUrl: './navbar.scss'
})
export class NavbarComponent implements OnInit {
  menuOpen = false;
  avatar: string | null = null;

  constructor(
    private auth: AuthService,
    private api: ApiService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    if (this.auth.isLoggedIn()) {
      this.loadAvatar();
    }
  }

  loadAvatar() {
    this.api.get('/auth/me').subscribe({
      next: (data: any) => {
        this.avatar = data.avatar || null;
        this.cdr.detectChanges();
      }
    });
  }

  isLoggedIn()  { return this.auth.isLoggedIn(); }
  getUsername() { return this.auth.getUsername(); }
  logout()      { this.auth.logout(); this.avatar = null; }
}