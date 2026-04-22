import * as THREE from 'https://unpkg.com/three@0.158.0/build/three.module.js';

(function () {
  const canvas = document.getElementById('hero-canvas');
  if (!canvas) return;

  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(canvas.clientWidth, canvas.clientHeight);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(70, canvas.clientWidth / canvas.clientHeight, 0.1, 1000);
  camera.position.set(0, 0, 6);

  // Particle field
  const COUNT = 2000;
  const positions = new Float32Array(COUNT * 3);
  for (let i = 0; i < COUNT; i++) {
    positions[i * 3]     = (Math.random() - 0.5) * 24;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 24;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 24;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const mat = new THREE.PointsMaterial({ color: 0x00ffc2, size: 0.035, transparent: true, opacity: 0.65 });
  scene.add(new THREE.Points(geo, mat));

  // Central wireframe octahedron
  const octa = new THREE.Mesh(
    new THREE.OctahedronGeometry(1.4, 0),
    new THREE.MeshBasicMaterial({ color: 0x00ffc2, wireframe: true, transparent: true, opacity: 0.2 })
  );
  scene.add(octa);

  // Inner icosahedron
  const ico = new THREE.Mesh(
    new THREE.IcosahedronGeometry(0.7, 0),
    new THREE.MeshBasicMaterial({ color: 0xff4500, wireframe: true, transparent: true, opacity: 0.15 })
  );
  scene.add(ico);

  // Mouse parallax
  let mx = 0, my = 0;
  document.addEventListener('mousemove', e => {
    mx = (e.clientX / window.innerWidth - 0.5) * 2;
    my = (e.clientY / window.innerHeight - 0.5) * 2;
  });

  window.addEventListener('resize', () => {
    camera.aspect = canvas.clientWidth / canvas.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(canvas.clientWidth, canvas.clientHeight);
  });

  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();
    octa.rotation.x = t * 0.25 + my * 0.3;
    octa.rotation.y = t * 0.4  + mx * 0.3;
    ico.rotation.x  = -t * 0.3 + my * 0.2;
    ico.rotation.y  = -t * 0.5 + mx * 0.2;
    scene.rotation.y = mx * 0.04;
    scene.rotation.x = my * 0.025;
    renderer.render(scene, camera);
  }
  animate();
})();
