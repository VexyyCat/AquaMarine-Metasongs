import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from '../../../environments/environment';


@Injectable({ providedIn: 'root' })
export class ApiService {
  private base = environment.apiUrl;

  constructor(private http: HttpClient) {}

  get(endpoint: string) {
    return this.http.get(`${this.base}${endpoint}`, this.getHeaders());
  }

  post(endpoint: string, body: any) {
    return this.http.post(`${this.base}${endpoint}`, body, this.getHeaders());
  }

  put(endpoint: string, body: any) {
    return this.http.put(`${this.base}${endpoint}`, body, this.getHeaders());
  }

  delete(endpoint: string) {
    return this.http.delete(`${this.base}${endpoint}`, this.getHeaders());
  }

  uploadFile(endpoint: string, formData: FormData) {
    const token = localStorage.getItem('token');
    const headers = token
      ? new HttpHeaders({ Authorization: `Bearer ${token}` })
      : new HttpHeaders();
    return this.http.post(`${this.base}${endpoint}`, formData, { headers });
  }

  private getHeaders() {
    const token = localStorage.getItem('token');
    return token
      ? { headers: new HttpHeaders({ Authorization: `Bearer ${token}` }) }
      : {};
  }
}