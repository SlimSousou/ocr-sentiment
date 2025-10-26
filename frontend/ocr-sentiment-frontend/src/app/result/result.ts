import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Api } from '../services/api';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { Navbar } from '../shared/navbar/navbar';
import { Router, RouterLink } from '@angular/router';

@Component({
  selector: 'app-result',
  standalone: true,
  imports: [CommonModule, MatButtonModule, MatIconModule, MatProgressSpinnerModule, Navbar,RouterLink],
  templateUrl: './result.html',
  styleUrl: './result.css'
})
export class Result implements OnInit {
  extractedText: string = '';
  sentimentLabel: string = '';
  sentimentScore: number = 0;
  animatedScore: number = 0;

  ngOnInit() {
    const nav = window.history.state;
    if (nav.result) {
      this.extractedText = nav.result.text || '';
      if (nav.result.sentiment) {
        this.sentimentLabel = nav.result.sentiment.label || '';
        this.sentimentScore = parseFloat(nav.result.sentiment.score) || 0;
        this.animateScore();
      }
    }
  }

  animateScore() {
    const target = this.sentimentScore * 100;
    const duration = 2000; // ms
    const frameRate = 1000 / 60; // 60fps
    const totalFrames = Math.round(duration / frameRate);
    let frame = 0;
    const step = target / totalFrames;
    this.animatedScore = 0;
    const interval = setInterval(() => {
      frame++;
      this.animatedScore += step;
      if (this.animatedScore >= target || frame >= totalFrames) {
        this.animatedScore = target;
        clearInterval(interval);
      }
    }, frameRate);
  }

  downloadResult() {
    // Implement result downloading (PDF/CSV)
  }

  constructor(private apiService: Api, private router: Router) {}
}
