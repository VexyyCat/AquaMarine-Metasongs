import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api';

@Component({
  selector: 'app-search',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './search.html',
  styleUrl: './search.scss'
})
export class SearchComponent implements OnInit {
  query    = '';
  results: any[] = [];
  allSongs: any[] = [];
  loading  = false;
  searched = false;
  error    = '';

  constructor(
    private api: ApiService,
    private route: ActivatedRoute,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    // Cargar todas las canciones al inicio
    this.loadAll();

    // Si viene con query params, buscar directamente
    this.route.queryParams.subscribe(params => {
      if (params['q']) {
        this.query = params['q'];
        this.search();
      }
    });
  }

  loadAll() {
    this.loading = true;
    this.api.get('/songs/').subscribe({
      next: (data: any) => {
        this.allSongs = data;
        this.results  = data;
        this.loading  = false;
        this.cdr.detectChanges();
      },
      error: () => { this.loading = false; }
    });
  }

  search() {
    if (!this.query.trim()) {
      this.results  = this.allSongs;
      this.searched = false;
      this.cdr.detectChanges();
      return;
    }
    this.loading  = true;
    this.searched = true;
    this.error    = '';

    this.api.get(`/songs/search?q=${encodeURIComponent(this.query)}`).subscribe({
      next: (data: any) => {
        this.results = data;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.error   = 'Error al buscar.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  goToDetail(song: any) {
    this.router.navigate(['/song', song._id]);
  }

  getSpotifyUrl(song: any) {
    return `https://open.spotify.com/search/${encodeURIComponent(
      `${song.artist || ''} ${song.title || ''}`)}`;
  }

  getYoutubeUrl(song: any) {
    return `https://www.youtube.com/results?search_query=${encodeURIComponent(
      `${song.artist || ''} ${song.title || ''}`)}`;
  }
}