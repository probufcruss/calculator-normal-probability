from flask import Flask, render_template, request
import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm
import io
import base64

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    probability = None
    quantile = None
    plot_url = None

    if request.method == 'POST':
        try:
            mean = float(request.form['mean'])
            std_dev = float(request.form['std_dev'])
            option = request.form['option']
            x = np.linspace(mean - 4*std_dev, mean + 4*std_dev, 1000)
            y = norm.pdf(x, mean, std_dev)

            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot(x, y, label='Distribuição Normal')

            if option in ['1','2','3']:
                x_value = float(request.form['x_value'])
                if option == '1':
                    probability = norm.cdf(x_value, mean, std_dev)
                    x_fill = np.linspace(mean - 4*std_dev, x_value, 500)
                elif option == '2':
                    probability = 1 - norm.cdf(x_value, mean, std_dev)
                    x_fill = np.linspace(x_value, mean + 4*std_dev, 500)
                else: 
                    if x_value >= mean:
                        probability = norm.cdf(x_value, mean, std_dev) - norm.cdf(mean, mean, std_dev)
                        x_fill = np.linspace(mean, x_value, 500)
                    else:
                        probability = norm.cdf(mean, mean, std_dev) - norm.cdf(x_value, mean, std_dev)
                        x_fill = np.linspace(x_value, mean, 500)

                y_fill = norm.pdf(x_fill, mean, std_dev)
                ax.fill_between(x_fill, y_fill, alpha=0.5, color='blue')
                ax.axvline(x_value, color='red', linestyle='--', linewidth=1.5)
                ax.annotate(f"P = {probability:.4f}", xy=(0.95,0.95), xycoords='axes fraction',
                            ha='right', va='top',
                            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="black", alpha=0.7))

            elif option == '4':
                p = float(request.form['prob_value'])
                quantile = norm.ppf(p, mean, std_dev)
                probability = p
                x_fill = np.linspace(mean - 4*std_dev, quantile, 500)
                y_fill = norm.pdf(x_fill, mean, std_dev)
                ax.fill_between(x_fill, y_fill, alpha=0.5, color='green')
                ax.axvline(quantile, color='red', linestyle='--', linewidth=1.5)
                ax.annotate(
                    f"p = {p:.4f}\nx = {quantile:.4f}",
                    xy=(0.05,0.95), xycoords='axes fraction',
                    ha='left', va='top',
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="black", alpha=0.7)
                )

            ax.set_title('Distribuição Normal')
            ax.set_xlabel('X')
            ax.set_ylabel('Densidade de Probabilidade')
            ax.grid(True)

            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            buf.seek(0)
            plot_url = base64.b64encode(buf.read()).decode('utf-8')
            buf.close()
            plt.close(fig)

        except Exception as e:
            print("Erro ao calcular:", e)

    return render_template('index.html',
                           probability=probability,
                           quantile=quantile,
                           plot_url=plot_url)

# if __name__ == '__main__':
#     app.run(debug=True)