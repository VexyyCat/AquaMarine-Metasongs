import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink, Router } from '@angular/router';
import { AuthService } from '../../core/services/auth';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './register.html',
  styleUrl: './register.scss'
})
export class RegisterComponent {
  username = ''; email = ''; password = ''; confirm = '';
  error = ''; loading = false;

  constructor(private auth: AuthService, private router: Router) {}

  register() {
    if (!this.username || !this.email || !this.password) {
      this.error = 'Completa todos los campos.'; return;
    }
    if (this.password !== this.confirm) {
      this.error = 'Las contraseñas no coinciden.'; return;
    }
    this.loading = true;
    this.error   = '';

    this.auth.register(this.username, this.email, this.password).subscribe({
      next: () => {
        this.loading = false;
        alert('¡Cuenta creada! Ahora inicia sesión.');
        this.router.navigate(['/login']);
      },
      error: (err) => {
        this.loading = false;
        this.error   = err.error?.error || 'Error al registrar.';
      }
    });
  }
}