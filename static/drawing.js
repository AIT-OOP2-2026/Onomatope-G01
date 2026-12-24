// 担当A：お絵かき
export class DrawingCanvas {
  constructor(canvas) {
    this.canvas = canvas;
    this.context = canvas.getContext('2d');
    // TODO(A): 線を描く、色、太さ、消しゴム（透明に戻す）、1つ戻す
  }

  // 約束：絵を背景が透明なPNGのBlobで返す（Promise）
  getImage() {
    return new Promise((resolve) => this.canvas.toBlob(resolve, 'image/png'));
  }
}
