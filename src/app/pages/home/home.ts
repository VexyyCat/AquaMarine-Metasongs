import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { ApiService } from '../../core/services/api';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  templateUrl: './home.html',
  styleUrl: './home.scss'
})
export class HomeComponent implements OnInit {
  query = '';
  stats = { total_songs: 0, total_searches: 0, total_artists: 0, total_genres: 0 };
  trending:   any[] = [];
  recent:     any[] = [];
  topGenres:  any[] = [];
  topArtists: any[] = [];
  allSongs:   any[] = [];
  loading = true;

  genreColors = ['#1f6feb','#f85149','#d29922','#00bcd4','#3fb950','#a371f7'];

  constructor(
    private api: ApiService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    // Cargar tendencias
    this.api.get('/trends/').subscribe({
      next: (data: any) => {
        this.stats      = data.stats        || this.stats;
        this.trending   = data.top_searches || [];
        this.topArtists = data.top_artists  || [];
        this.recent     = data.recent_songs || [];

        const genres    = data.top_genres   || [];
        const maxTotal  = genres.length > 0 ? genres[0].total : 1;
        this.topGenres  = genres.map((g: any, i: number) => ({
          ...g,
          color:   this.genreColors[i % this.genreColors.length],
          percent: Math.round((g.total / maxTotal) * 100)
        }));

        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => { this.loading = false; this.cdr.detectChanges(); }
    });

    // Cargar todas las canciones para el catálogo
    this.api.get('/songs/').subscribe({
      next: (data: any) => {
        this.allSongs = data;
        this.cdr.detectChanges();
      },
      error: () => {}
    });
  }

  search() {
    if (this.query.trim())
      this.router.navigate(['/search'], { queryParams: { q: this.query } });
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