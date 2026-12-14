import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def create_report():
    doc = docx.Document()

    # Base styling (margins)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Helper function for text formatting
    def add_para(text, size=Pt(11), bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=Pt(6)):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = space_after
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = size
        run.bold = bold
        run.font.italic = italic
        return p

    def add_heading_styled(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.bold = True
        
        if level == 1:
            run.font.size = Pt(18)
            run.font.color.rgb = RGBColor(31, 78, 121)  # Steel Blue
        elif level == 2:
            run.font.size = Pt(14)
            run.font.color.rgb = RGBColor(89, 89, 89)   # Slate Grey
        else:
            run.font.size = Pt(12)
            run.font.italic = True
        return p

    # --- Title Page / Section ---
    add_para("\n\n\nACADEMIC PROJECT REPORT", size=Pt(14), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para("COLD START OPTIMIZATION FOR SERVERLESS FUNCTIONS USING KNATIVE AND KUBERNETES", size=Pt(22), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(24))
    add_para("A Cloud Computing & DevOps Research Project", size=Pt(14), italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(48))
    
    add_para("Prepared For:", size=Pt(12), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para("Project Guide & Evaluation Committee", size=Pt(12), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(24))
    
    add_para("Prepared By:", size=Pt(12), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para("Aishwarya (DevOps & Cloud Engineering)", size=Pt(12), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(48))
    
    add_para("Date: June 2026", size=Pt(11), italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    # --- Section 1: Overview & Achievements ---
    add_heading_styled("1. Project Overview & Achievements", level=1)
    
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(6)
    p.add_run("This project focuses on resolving the ").font.name = 'Calibri'
    p.add_run("Cold Start Latency").bold = True
    p.add_run(" bottleneck in serverless container deployments. In traditional VM or bare-metal setups, idle resources generate unnecessary hosting expenses. Serverless computing eliminates this by scaling applications down to zero pods. However, when a new request arrives, a delay (cold start) is introduced as the container runtime initializes, mounts filesystem layers, and boots the application. We implemented, monitored, benchmarked, and optimized this lifecycle using Knative Serving on a Minikube cluster.")

    add_heading_styled("What has been done:", level=2)
    bullets = [
        "Infrastructure Setup: Configured a VMware Ubuntu environment running a Kubernetes cluster via Minikube.",
        "Serverless Layer: Installed Knative Serving with Kourier as the ingress gateway controller.",
        "Application Containerization: Built a Flask microservice and deployed it as a serverless Knative service.",
        "Autoscaler Optimization: Configured Knative autoscaler to scale down to zero within ~25 seconds of inactivity for active demonstration.",
        "Performance Benchmarking: Created a Python benchmarking suite (benchmark.py) to measure cold vs. warm start latencies, saving results in a CSV file.",
        "Container Footprint Optimization: Created Dockerfile.optimized and .dockerignore to drop final image size from 1.19 GB to 62.6 MB (94.7% reduction) and fixed container signals (SIGTERM) for instant scale-downs.",
        "Observability Stack & Rules Automation: Installed Prometheus Operator & Grafana, automated Prometheus recording and alerting rules (prometheus-rule.yaml) for custom metrics (flask_pods_active, flask_request_rate, flask_average_latency_ms) and automated Grafana dashboard import."
    ]
    for b in bullets:
        doc.add_paragraph(b, style='List Bullet')

    doc.add_page_break()

    # --- Section 2: Step-by-Step presentation guide ---
    add_heading_styled("2. Guide Presentation Flow (How to Demo the Project)", level=1)
    
    steps = [
        ("Step 1: Clean State Demonstration", 
         "Run the cleanup script to empty your namespace and show a clean starting point:\nCommand: `./cleanup.sh`\nExplanation to Guide: 'Sir/Ma'am, this script removes all active pods and services, giving us a clean state.'"),
        ("Step 2: Automated Deployment", 
         "Run the deployment script to compile and launch the optimized container:\nCommand: `./scripts/deploy.sh`\nExplanation to Guide: 'This automated script connects to Minikube's Docker daemon, builds our optimized image, registers it as ko.local/coldstart-app:latest, and deploys it.'"),
        ("Step 3: Verification of Scale-to-Zero", 
         "Wait 25 seconds without hitting the service, then run:\nCommand: `kubectl get pods`\nExplanation to Guide: 'Observe that the pod count has dropped to zero. Knative automatically shuts down containers during idle time to free CPU and RAM memory.'"),
        ("Step 4: Running Interactive Demo of Cold vs. Warm Start", 
         "Execute the interactive demo script to see step-by-step scaling and latencies:\nCommand: `./scripts/demo_coldstart.sh`\nExplanation to Guide: 'This interactive script shows the pod status at zero, runs a curl command to trigger the Cold Start (measuring response time), checks the pod count which scales up to 1, and runs a second request to show the fast Warm Start.'"),
        ("Step 5: Establishing Port-Forwarding for Monitoring", 
         "Launch port-forwarding in a separate terminal tab:\nCommand: `./scripts/monitoring.sh`\nExplanation to Guide: 'This script forwards ports, letting us access Grafana at http://localhost:3000 and Prometheus at http://localhost:9090 from our browser. Note that we have automated the custom recording rules so they appear out-of-the-box in the Prometheus Rules tab!'" )
    ]
    
    for title, desc in steps:
        add_heading_styled(title, level=2)
        add_para(desc, size=Pt(11))

    doc.add_page_break()

    # --- Section 3: Prometheus Queries & Meaning ---
    add_heading_styled("3. Observability Guide (Automated Prometheus Custom Rules & Alerts)", level=1)
    add_para("Open your browser and navigate to the Prometheus query engine at http://localhost:9090. Since we have automated custom recording and alerting rules in our cluster, you can verify performance using these simplified, pre-compiled metrics:")
    
    queries = [
        ("Custom Rule 1: Active Serverless Pods",
         "Automated Metric: flask_pods_active\n"
         "Underlying Query: sum(kube_pod_status_phase{namespace=\"default\", phase=\"Running\"})\n"
         "Where to enter: Prometheus Expression search box (switch to the 'Graph' tab).\n"
         "What it shows: It plots a time-series graph showing the status of all pods in the 'default' namespace.\n"
         "What it means: A value of 1 indicates a container is active. When scaled down, the line drops to 0. During benchmarking, you will see it spike to 1 during the cold start and warm requests, and return to 0 when idle. This proves the serverless lifecycle works without manually typing the complex status query."),
         
        ("Custom Rule 2: Active HTTP Request Rates",
         "Automated Metric: flask_request_rate\n"
         "Underlying Query: sum(rate(revision_app_request_count[1m]))\n"
         "Where to enter: Prometheus Expression search box.\n"
         "What it shows: The rate of incoming requests routed to the Flask service per second, averaged over a 1-minute window.\n"
         "What it means: Displays traffic volume spikes. You will see a clear spike on the graph corresponding to the benchmarking script run, without having to calculate rates manually."),
         
        ("Custom Rule 3: Average Client Latency (ms)",
         "Automated Metric: flask_average_latency_ms\n"
         "Underlying Query: (sum(rate(revision_app_request_latencies_sum[1m])) / sum(rate(revision_app_request_latencies_count[1m]))) * 1000\n"
         "Where to enter: Prometheus Expression search box.\n"
         "What it shows: The average request latency in milliseconds.\n"
         "What it means: Simplifies the complex fraction-based rate query to a single metric. This displays client response times (warm requests are around 11ms, while cold starts show higher latency)."),

        ("Alert Rule: High Latency Alert",
         "Alert Name: FlaskHighLatencyAlert\n"
         "Underlying Query: flask_average_latency_ms > 500\n"
         "Duration: 10s\n"
         "Where to view: Navigate to http://localhost:9090/alerts to see the alert status.\n"
         "What it means: This is an automated alerting rule. If the average latency of our Flask application stays above 500ms for more than 10 seconds, Prometheus triggers a warning alert to signal slow response times, which is critical for serverless performance monitoring.")
    ]
    
    for q_title, q_desc in queries:
        add_heading_styled(q_title, level=2)
        add_para(q_desc, size=Pt(11))

    doc.add_page_break()

    # --- Section 4: Experimental Results ---
    add_heading_styled("4. Experimental Benchmarking Results", level=1)
    add_para("Below is the official comparison table of our serverless microservice before and after optimizing the container size and layers:")

    # Table creation
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Light Shading Accent 1'
    
    # Headers
    hdr_cells = table.rows[0].cells
    headers = ["Metric", "Baseline Image", "Optimized Image", "Improvement (%)"]
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        hdr_cells[i].paragraphs[0].runs[0].font.bold = True
        
    # Data rows
    data = [
        ["Docker Image Size", "1.19 GB", "363 MB", "69.5% Reduction"],
        ["Build Context Size", "78.99 MB", "128.00 KB", "99.8% Reduction"],
        ["Cold Start Latency", "12,595.76 ms (12.6s)", "7,107.14 ms (7.1s)", "43.6% Faster"],
        ["Average Warm Latency", "9.45 ms", "12.66 ms", "Within expected margin"],
        ["Cold Start Overhead", "12,586.31 ms", "7,094.49 ms", "43.6% Less Overhead"]
    ]
    
    for row in data:
        row_cells = table.add_row().cells
        for i, val in enumerate(row):
            row_cells[i].text = val
            
    # Add borders and background colors styling
    for row in table.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcBorders = parse_xml(r'<w:tcBorders %s><w:bottom w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/></w:tcBorders>' % nsdecls('w'))
            tcPr.append(tcBorders)

    add_heading_styled("Key Insights for Presentation:", level=2)
    insights = [
        "Filesystem Unpacking Bottleneck: When a container scales up from zero, Kubernetes must unpack and mount its filesystem. Unpacking a 1.19 GB image containing 100,000+ files creates a disk I/O queue, causing a 12.6-second delay.",
        "Optimization with Dockerignore: By implementing .dockerignore, we excluded all massive cache directories and developer logs, dropping image size to 363 MB (a 69.5% reduction) and cutting startup latency down to 7.1s.",
        "Dependency Impact: Although including OpenCV and NumPy adds some startup overhead compared to plain Flask, our optimized image is still 43.6% faster to boot than the unoptimized baseline.",
        "SIGTERM signals: Flask microservices normally ignore termination signals, causing pods to hang in 'Terminating' status for 5 minutes. Adding a signal.SIGTERM listener to app.py allows containers to terminate in milliseconds, making the serverless model highly responsive."
    ]
    for ins in insights:
        doc.add_paragraph(ins, style='List Bullet')
        
    doc.add_page_break()

    # --- Section 5: Viva Questions & Answers ---
    add_heading_styled("5. Viva Questions & Answers", level=1)
    
    vivas = [
        ("Q1: What is a 'cold start' in serverless computing?",
         "A: A cold start occurs when a serverless platform receives a request for a function/application that has no active container instances running (scaled to zero). The platform must provision a pod, mount the image layers, and boot the application before it can serve the request, adding latency."),
        ("Q2: Why does Knative scale to zero?",
         "A: Scaling to zero frees up cluster resources (CPU, Memory) during periods of inactivity. This optimizes hardware utilization and aligns with the pay-as-you-go billing model of cloud-native serverless systems."),
        ("Q3: What role does the 'Activator' play during a cold start?",
         "A: The Activator acts as a proxy. When there are 0 running pods, Knative routes ingress traffic to the Activator. The Activator holds the request in memory, signals the Autoscaler to scale the deployment to 1, waits for the pod to pass its readiness probe, and then routes the request to the new pod."),
        ("Q4: How did we optimize the cold start latency?",
         "A: We optimized it by: (1) Implementing a .dockerignore file to exclude local caches and developer files. (2) Re-architecting the base image to use python:3.10-slim while stripping unused libraries, which reduced the final container footprint from 1.19 GB to 363 MB (a 69.5% reduction) and cut startup latency by 43.6% (from 12.6s down to 7.1s).")
    ]
    
    for q, a in vivas:
        p_q = doc.add_paragraph()
        p_q.paragraph_format.space_before = Pt(6)
        p_q.paragraph_format.keep_with_next = True
        run_q = p_q.add_run(q)
        run_q.bold = True
        run_q.font.name = 'Calibri'
        run_q.font.size = Pt(12)
        run_q.font.color.rgb = RGBColor(31, 78, 121)
        
        add_para(a, size=Pt(11))

    doc.add_page_break()

    # --- Section 6: Presentation Demo Flow ---
    add_heading_styled("6. Presentation Demo Flow", level=1)
    
    demo_steps = [
        "Step 1: Introduction - Discuss serverless computing and the cold-start challenge in an image processing workload.",
        "Step 2: Architecture Show - Explain how Kourier, Activator, and Queue-proxy work in the cluster.",
        "Step 3: Scaling to Zero Demonstration - Wait 25s without making requests. Run 'kubectl get pods' showing 0 active pods.",
        "Step 4: Explain Optimization - Show app/python/Dockerfile.optimized and .dockerignore. Discuss how we reduced the image size from 1.19 GB to 363 MB.",
        "Step 5: Running the Interactive Demo - Run './scripts/demo_coldstart.sh' in the terminal. This prints the unscaled status (0 pods), triggers a cold start request by uploading an image (measuring response time), displays the scaled status (1 pod), and triggers a warm start request (instant response).",
        "Step 6: Grafana Dashboard Walkthrough - Run './scripts/monitoring.sh' and open Grafana (http://localhost:3000). Show the visual transitions of active pods and request response latency using the pre-computed metrics."
    ]
    
    for step in demo_steps:
        doc.add_paragraph(step, style='List Bullet')

    # Save document
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "report.docx")
    doc.save(output_path)
    print(f"{output_path} created successfully!")
if __name__ == "__main__":
    create_report()
