import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api';
import { AuthService } from '../../core/services/auth';

@Component({
  selector: 'app-song-detail',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './song-detail.html',
  styleUrl: './song-detail.scss'
})
export class SongDetailComponent implements OnInit {
  song: any    = null;
  loading      = true;
  error        = '';
  isFavorite   = false;
  favMessage   = '';

  constructor(
    private route: ActivatedRoute,
    private api: ApiService,
    private auth: AuthService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    const id = this.route.snapshot.paramMap.get('id');
    if (!id) { this.error = 'ID no válido'; this.loading = false; return; }

    this.api.get(`/songs/${id}`).subscribe({
      next: (data: any) => {
        this.song    = data;
        this.loading = false;
        this.cdr.detectChanges();

        // Verificar si es favorito
        if (this.auth.isLoggedIn()) {
          this.api.get(`/favorites/check/${id}`).subscribe({
            next: (r: any) => {
              this.isFavorite = r.is_favorite;
              this.cdr.detectChanges();
            }
          });
        }
      },
      error: () => {
        this.error   = 'Canción no encontrada.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  toggleFavorite() {
    if (!this.auth.isLoggedIn()) {
      this.favMessage = 'Inicia sesión para guardar favoritos.';
      return;
    }
    const id = this.song._id;
    if (this.isFavorite) {
      this.api.delete(`/favorites/${id}`).subscribe({
        next: () => {
          this.isFavorite = false;
          this.favMessage = 'Eliminado de favoritos.';
          this.cdr.detectChanges();
        }
      });
    } else {
      this.api.post(`/favorites/${id}`, {}).subscribe({
        next: () => {
          this.isFavorite = true;
          this.favMessage = '¡Agregado a favoritos!';
          this.cdr.detectChanges();
        }
      });
    }
    setTimeout(() => { this.favMessage = ''; this.cdr.detectChanges(); }, 3000);
  }

  getSpotifyUrl() {
    return `https://open.spotify.com/search/${encodeURIComponent(
      `${this.song?.artist || ''} ${this.song?.title || ''}`)}`;
  }

  getYoutubeUrl() {
    return `https://www.youtube.com/results?search_query=${encodeURIComponent(
      `${this.song?.artist || ''} ${this.song?.title || ''}`)}`;
  }

  downloadZip() {
    window.open(`http://localhost:8000/songs/download-zip/${this.song._id}`, '_blank');
  }

  isLoggedIn() { return this.auth.isLoggedIn(); }
}