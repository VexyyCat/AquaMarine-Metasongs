import { Component, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api';
import { AuthService } from '../../core/services/auth';
import { Router } from '@angular/router';

@Component({
  selector: 'app-upload',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './upload.html',
  styleUrl: './upload.scss'
})
export class UploadComponent {
  file: File | null = null;
  metadata: any     = null;
  loading   = false;
  progress  = 0;
  isDragging = false;
  songId    = '';
  error     = '';

  get spotifyUrl() {
    return `https://open.spotify.com/search/${encodeURIComponent(
      `${this.metadata?.artist || ''} ${this.metadata?.title || ''}`)}`;
  }
  get youtubeUrl() {
    return `https://www.youtube.com/results?search_query=${encodeURIComponent(
      `${this.metadata?.artist || ''} ${this.metadata?.title || ''}`)}`;
  }

  constructor(
    private api: ApiService,
    private auth: AuthService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  isLoggedIn() { return this.auth.isLoggedIn(); }

  onDragOver(e: DragEvent)  { e.preventDefault(); this.isDragging = true; }
  onDragLeave(e: DragEvent) { e.preventDefault(); this.isDragging = false; }

  onDrop(e: DragEvent) {
    e.preventDefault();
    this.isDragging = false;
    const f = e.dataTransfer?.files[0];
    if (f) this.setFile(f);
  }

  onFileSelected(e: any) { this.setFile(e.target.files[0]); }

  setFile(f: File) {
    const ext = '.' + f.name.split('.').pop()?.toLowerCase();
    if (!['.mp3', '.flac', '.ogg'].includes(ext)) {
      this.error = 'Solo se permiten MP3, FLAC u OGG'; return;
    }
    this.file     = f;
    this.metadata = null;
    this.progress = 0;
    this.error    = '';
    this.cdr.detectChanges();
  }

  upload() {
    if (!this.file) return;

    if (!this.auth.isLoggedIn()) {
      this.error = 'Debes iniciar sesión para subir archivos.';
      return;
    }

    this.loading  = true;
    this.progress = 0;
    this.error    = '';
    this.metadata = null;
    this.cdr.detectChanges();

    const interval = setInterval(() => {
      if (this.progress < 85) this.progress += 5;
      this.cdr.detectChanges();
    }, 200);

    const form = new FormData();
    form.append('file', this.file);

    this.api.uploadFile('/songs/upload', form).subscribe({
      next: (res: any) => {
        clearInterval(interval);
        this.progress = 100;
        this.cdr.detectChanges();

        if (res && res.metadata) {
          this.metadata = { ...res.metadata };
          this.songId   = res.song_id || '';
        } else {
          this.error = 'El servidor no devolvió metadatos.';
        }
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        clearInterval(interval);
        this.loading  = false;
        this.progress = 0;
        this.error    = err.error?.error || 'Error al procesar el archivo.';
        if (err.status === 401) {
          this.router.navigate(['/login']);
        }
        this.cdr.detectChanges();
      }
    });
  }

  downloadZip() {
    if (!this.songId) return;
    window.open(`http://localhost:8000/songs/download-zip/${this.songId}`, '_blank');
  }

  clear() {
    this.file     = null;
    this.metadata = null;
    this.progress = 0;
    this.error    = '';
    this.songId   = '';
    this.cdr.detectChanges();
  }
}