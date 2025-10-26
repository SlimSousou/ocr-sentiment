import { Component, ViewChild, ElementRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Api } from '../services/api';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { Navbar } from '../shared/navbar/navbar';
import { Router } from '@angular/router';

@Component({
  selector: 'app-upload',
  standalone: true,
  imports: [CommonModule, MatButtonModule, MatIconModule, Navbar],
  templateUrl: './upload.html',
  styleUrl: './upload.css'
})
export class UploadComponent{
  @ViewChild('fileInput') fileInput!: ElementRef<HTMLInputElement>;
  selectedFile: File | null = null;
  result: any = null;
  previewUrl: string | null = null;

  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.selectedFile = input.files[0];
      this.previewUrl = URL.createObjectURL(this.selectedFile);
    }
  }

  triggerFileInput() {
    this.fileInput.nativeElement.click();
  }

  onDrop(event: DragEvent) {
    event.preventDefault();
    if (event.dataTransfer && event.dataTransfer.files.length > 0) {
      this.selectedFile = event.dataTransfer.files[0];
      this.previewUrl = URL.createObjectURL(this.selectedFile);
    }
  }

  onDragOver(event: DragEvent) {
    event.preventDefault();
  }

  startAnalysis() {
    if (this.selectedFile) {
      this.apiService.uploadImage(this.selectedFile).subscribe(res => {
        // Navigate to the result page with the analysis result
        this.router.navigate(['/result'], { state: { result: res } });
      });
    }
  }

  constructor(private apiService: Api, private router: Router) { }
}


