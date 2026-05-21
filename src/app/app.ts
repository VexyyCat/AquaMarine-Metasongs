import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { NavbarComponent } from './components/navbar/navbar';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, NavbarComponent],
  template: `
    <app-navbar></app-navbar>
    <div class="app-body">
      <router-outlet></router-outlet>
    </div>
  `,
  styles: [`
    .app-body { min-height: calc(100vh - 60px); }
  `]
})
export class App {}